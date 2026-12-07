"""Translate declarations and project actual ledger records at the Tabacus boundary."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime
from functools import cached_property
from typing import assert_never

import tabacus_rules as model

from ..declaration import vocabulary as v
from ..declaration.amounts import Money, cents
from ..results import ExpenseFacts, PaymentFacts, Recording, Rejected, Snapshot


def _day(value: str) -> model.CalendarDate:
    return model.CalendarDate(date.fromisoformat(value))


def _instant(value: str) -> model.Instant:
    return model.Instant(datetime.fromisoformat(value))


def _utc(instant: model.Instant) -> str:
    return instant.value.isoformat().replace("+00:00", "Z")


def canonical_instant(value: str) -> str:
    return _utc(_instant(value))


def _weights(weights: Mapping[v.Member, int]) -> model.SplitWeights:
    return model.SplitWeights(
        {model.MemberId(m.id): model.ShareWeight(w) for m, w in weights.items()}
    )


def _payers(payers: v.Payers) -> model.ExpensePayers:
    if isinstance(payers, v.Member):
        return model.MemberId(payers.id)
    return {model.MemberId(m.id): model.NonNegativeCents(a.cents) for m, a in payers.items()}


def _change(action: v.Action) -> model.Change:
    match action:
        case v.Pay():
            return model.RecordPayment(
                model.PaymentId(action.id),
                _day(action.on),
                model.MemberId(action.sender.id),
                model.MemberId(action.recipient.id),
                model.PositiveCents(action.amount.cents),
            )
        case v.DefineTerms():
            return model.DefineSplit(
                model.SplitId(action.definition.split_id),
                model.DefinitionId(action.definition.id),
                _day(action.on),
                _weights(action.shares),
            )
        case v.CorrectTerms():
            return model.EditSplitDefinition(
                model.DefinitionId(action.definition_id), _weights(action.shares)
            )
        case v.Charge():
            split = action.split
            return model.AddExpense(
                model.ExpenseId(action.expense.id),
                _day(action.on),
                model.NonNegativeCents(action.amount.cents),
                _payers(action.paid_by),
                split_id=model.SplitId(split.id) if isinstance(split, v.NamedSplit) else None,
                one_off_shares=None if isinstance(split, v.NamedSplit) else _weights(split),
            )
        case v.CorrectCharge():
            return model.EditExpenseCharge(
                model.ExpenseId(action.expense.id),
                model.NonNegativeCents(action.amount.cents),
                None if action.paid_by is None else _payers(action.paid_by),
            )
        case _:
            assert_never(action)


@dataclass(frozen=True)
class Ledger:
    """One execution-only handle. Project each immutable snapshot at most once."""

    _circle: model.Circle

    @classmethod
    def create(cls, start: v.CircleSpec) -> Ledger:
        return cls(
            model.Circle.create(start.name, {model.MemberId(m.id): m.name for m in start.members})
        )

    def attempt(self, action: v.RecordedAction) -> Ledger | Rejected:
        try:
            successor = self._circle.with_change(
                _change(action.action),
                by=model.MemberId(action.recorder.id),
                recorded_at=_instant(action.at),
            )
        except model.RuleViolation as error:
            return Rejected(str(error))
        return Ledger(successor)

    def _member(self, id: model.MemberId) -> v.Member:
        # An expected history entry can name someone outside this group.
        return v.Member(id, self._circle.members.get(id, str(id)))

    def _shares(self, weights: model.SplitWeights) -> frozendict[v.Member, int]:
        return frozendict((self._member(m), int(w)) for m, w in weights.items())

    def _amounts(self, amounts: Mapping[model.MemberId, int]) -> frozendict[v.Member, Money]:
        return frozendict((self._member(m), cents(a)) for m, a in amounts.items())

    def _paid_by(self, value: model.ExpensePayers) -> v.Payers:
        if isinstance(value, Mapping):
            return self._amounts(value)
        return self._member(value)

    def _split(self, bill: model.AddExpense) -> v.NamedSplit | frozendict[v.Member, int]:
        if bill.one_off_shares is not None:
            return self._shares(bill.one_off_shares)
        assert bill.split_id is not None
        return v.NamedSplit(bill.split_id)

    def _definition(self, terms: model.DefineSplit) -> v.DefineTerms:
        return v.DefineTerms(
            v.DatedDefinition(terms.split_id, terms.definition_id),
            terms.effective_on.value.isoformat(),
            self._shares(terms.shares),
        )

    def _action(self, change: model.Change) -> v.Action:
        match change:
            case model.RecordPayment():
                return v.Pay(
                    change.payment_id,
                    self._member(change.sender),
                    self._member(change.recipient),
                    cents(change.amount_cents),
                    change.date.value.isoformat(),
                )
            case model.DefineSplit():
                return self._definition(change)
            case model.EditSplitDefinition():
                return v.CorrectTerms(change.definition_id, self._shares(change.shares))
            case model.AddExpense():
                return v.Charge(
                    v.expense(change.expense_id),
                    cents(change.charge_cents),
                    change.date.value.isoformat(),
                    self._paid_by(change.paid_by),
                    self._split(change),
                )
            case model.EditExpenseCharge():
                return v.CorrectCharge(
                    v.expense(change.expense_id),
                    cents(change.charge_cents),
                    None if change.paid_by is None else self._paid_by(change.paid_by),
                )
            case _:
                assert_never(change)

    def canonical_edit(self, edit: v.RecordedAction) -> v.RecordedAction:
        """Normalize an expected edit for value comparison with actual history."""
        return v.RecordedAction(
            self._action(_change(edit.action)), edit.recorder, canonical_instant(edit.at)
        )

    @cached_property
    def snapshot(self) -> Snapshot:
        circle = self._circle
        view = model.explore(circle)
        history = tuple(
            v.RecordedAction(self._action(e.change), self._member(e.by), _utc(e.recorded_at))
            for e in circle.history
        )
        recorders = {
            e.action.id: Recording(e.recorder, e.at) for e in history if isinstance(e.action, v.Pay)
        }
        payments: dict[str, PaymentFacts] = {
            p.payment_id: PaymentFacts(
                self._member(p.sender),
                self._member(p.recipient),
                cents(p.amount_cents),
                p.date.value.isoformat(),
                recorders[p.payment_id],
            )
            for p in circle.payments
        }
        expenses: dict[str, ExpenseFacts] = {}
        for bill in circle.expenses:
            breakdown = view.expenses[bill.expense_id]
            expenses[bill.expense_id] = ExpenseFacts(
                cents(bill.charge_cents),
                bill.date.value.isoformat(),
                self._amounts(bill.contributions),
                self._split(bill),
                breakdown.definition_id,
                self._amounts(breakdown.shares_cents),
            )
        suggestions = tuple(
            v.Transfer(self._member(t.sender), self._member(t.recipient), cents(t.amount_cents))
            for t in view.suggested_payments
        )
        return Snapshot(
            circle.name,
            self._amounts(view.balances_cents),
            tuple(self._definition(d) for d in circle.definitions),
            frozendict(expenses),
            frozendict(payments),
            suggestions,
            history,
        )
