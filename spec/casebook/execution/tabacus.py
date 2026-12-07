"""Translate declarations and project actual ledger records at the Tabacus boundary."""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime
from functools import cached_property
from typing import assert_never

import tabacus_rules as model

from ..declaration import vocabulary as v
from ..declaration.amounts import cents
from ..results import ExpenseFacts, PaymentFacts, Recording, Rejected, Snapshot


def _day(value: str) -> model.CalendarDate:
    return model.CalendarDate(date.fromisoformat(value))


def _instant(value: str) -> model.Instant:
    return model.Instant(datetime.fromisoformat(value))


def _utc(instant: model.Instant) -> str:
    return instant.value.isoformat().replace("+00:00", "Z")


def canonical_instant(value: str) -> str:
    """Return the supplied recording instant in UTC using the Z suffix.

    Supply an ISO timestamp with a time-zone offset. A timestamp with no offset
    raises a rule violation. Malformed timestamp text raises ValueError.

    >>> from casebook.execution.tabacus import canonical_instant
    >>> canonical_instant("2026-09-13T01:00:00-08:00")
    '2026-09-13T09:00:00Z'
    """
    return _utc(_instant(value))


def _weights(weights: Mapping[v.Member, int]) -> model.SplitWeights:
    """Build Tabacus split weights from the counts supplied in a declaration."""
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
                _weights(action.weights),
            )
        case v.CorrectTerms():
            return model.EditSplitDefinition(
                model.DefinitionId(action.definition_id), _weights(action.weights)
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
    """The execution adapter for one immutable Tabacus Circle.

    An attempt uses the real financial rules and returns either a successor ledger or
    a rejection. The snapshot exposes the resulting facts in Casebook's read-only
    result types.
    """

    _circle: model.Circle

    @classmethod
    def create(cls, start: v.CircleSpec) -> Ledger:
        """Create the initial ledger for the declared Circle. It contains the founding
        members, all with zero balances, and an empty history.
        """
        return cls(
            model.Circle.create(start.name, {model.MemberId(m.id): m.name for m in start.members})
        )

    def attempt(self, action: v.RecordedAction) -> Ledger | Rejected:
        """Try one recorded action against this ledger.

        On acceptance, return a new Ledger containing the accepted edit. On a Tabacus
        rule violation, return Rejected with the original reason. The current ledger
        stays available in both cases. Other exceptions propagate.
        """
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

    def _weights(self, weights: model.SplitWeights) -> v.ShareWeights:
        """Read the agreed weight for each participant using Casebook member references."""
        return frozendict((self._member(m), int(w)) for m, w in weights.items())

    def _amounts(self, amounts: Mapping[model.MemberId, int]) -> v.AmountsByMember:
        """Read each member's amount in cents as Money, preserving its sign."""
        return frozendict((self._member(m), cents(a)) for m, a in amounts.items())

    def _paid_by(self, value: model.ExpensePayers) -> v.Payers:
        if isinstance(value, Mapping):
            return self._amounts(value)
        return self._member(value)

    def _split(self, expense: model.AddExpense) -> v.SplitAgreement:
        if expense.one_off_shares is not None:
            return self._weights(expense.one_off_shares)
        assert expense.split_id is not None
        return v.NamedSplit(expense.split_id)

    def _definition(self, terms: model.DefineSplit) -> v.DefineTerms:
        return v.DefineTerms(
            definition=v.DatedDefinition(split_id=terms.split_id, id=terms.definition_id),
            on=terms.effective_on.value.isoformat(),
            weights=self._weights(terms.shares),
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
                return v.CorrectTerms(
                    definition_id=change.definition_id,
                    weights=self._weights(change.shares),
                )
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
        """Convert an expected action to the representation used by ledger history.

        This puts amounts, split terms, and the recording instant in the same form as
        an accepted edit. The history check compares that value with the actual
        ledger history. The conversion adds no edit to the group.
        """
        return v.RecordedAction(
            self._action(_change(edit.action)), edit.recorder, canonical_instant(edit.at)
        )

    @cached_property
    def snapshot(self) -> Snapshot:
        """Read the current Circle's financial facts as an immutable Casebook snapshot.
        The projection is computed once per ledger and reused by later checks on that
        state.
        """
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
                sender=self._member(p.sender),
                recipient=self._member(p.recipient),
                amount=cents(p.amount_cents),
                day=p.date.value.isoformat(),
                recording=recorders[p.payment_id],
            )
            for p in circle.payments
        }
        expenses: dict[str, ExpenseFacts] = {}
        for expense in circle.expenses:
            breakdown = view.expenses[expense.expense_id]
            expenses[expense.expense_id] = ExpenseFacts(
                charge=cents(expense.charge_cents),
                day=expense.date.value.isoformat(),
                paid_by=self._amounts(expense.contributions),
                split=self._split(expense),
                definition_id=breakdown.definition_id,
                shares=self._amounts(breakdown.shares_cents),
            )
        suggestions = tuple(
            v.Transfer(self._member(t.sender), self._member(t.recipient), cents(t.amount_cents))
            for t in view.suggested_payments
        )
        return Snapshot(
            name=circle.name,
            balances=self._amounts(view.balances_cents),
            definitions=tuple(self._definition(d) for d in circle.definitions),
            expenses=frozendict(expenses),
            payments=frozendict(payments),
            suggestions=suggestions,
            history=history,
        )
