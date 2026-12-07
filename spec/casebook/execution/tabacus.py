"""Translate declarations and project actual ledger records at the Tabacus boundary."""

from collections.abc import Mapping
from dataclasses import dataclass
from functools import cached_property
from typing import assert_never

import tabacus_rules as model

from ..declaration import vocabulary as v
from ..declaration.amounts import cents
from ..results import (
    Accepted,
    ExpenseFacts,
    PaymentFacts,
    Recording,
    Rejected,
    Snapshot,
    UnrecordableEdit,
)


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
                action.on,
                model.MemberId(action.sender.id),
                model.MemberId(action.recipient.id),
                model.PositiveCents(action.amount.cents),
            )
        case v.DefineTerms():
            return model.DefineSplit(
                action.definition.split_id,
                action.definition.id,
                action.on,
                _weights(action.weights),
            )
        case v.CorrectTerms():
            return model.EditSplitDefinition(
                split_id=action.definition.split_id,
                definition_id=action.definition.id,
                weights=_weights(action.weights),
            )
        case v.Charge():
            split = action.split
            return model.AddExpense(
                model.ExpenseId(action.expense.id),
                action.on,
                model.NonNegativeCents(action.amount.cents),
                _payers(action.paid_by),
                split=split.id if isinstance(split, v.NamedSplit) else _weights(split),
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

    def attempt(self, action: v.RecordedAction) -> tuple[Ledger, Accepted | Rejected]:
        """Return the candidate ledger and the outcome of attempting this action.

        Acceptance supplies the successor and its recorded edit. A rule violation
        supplies the current ledger and the reason. The runner decides whether
        to commit the candidate.
        """
        try:
            successor = self._circle.with_change(
                _change(action.action),
                by=model.MemberId(action.recorder.id),
                recorded_at=action.at,
            )
        except model.RuleViolation as error:
            return self, Rejected(str(error))

        candidate = Ledger(successor)
        return candidate, Accepted(candidate._recorded_edit(successor.history[-1]))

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

    def _split(self, split: model.SplitId | model.SplitWeights) -> v.SplitAgreement:
        if isinstance(split, model.SplitWeights):
            return self._weights(split)
        return v.NamedSplit(split)

    def _definition(self, terms: model.DefineSplit) -> v.DefineTerms:
        return v.DefineTerms(
            definition=v.DatedDefinition(split_id=terms.split_id, id=terms.definition_id),
            on=terms.effective_on,
            weights=self._weights(terms.weights),
        )

    def _action(self, change: model.Change) -> v.Action:
        match change:
            case model.RecordPayment():
                return v.Pay(
                    change.payment_id,
                    self._member(change.sender),
                    self._member(change.recipient),
                    cents(change.amount_cents),
                    change.date,
                )
            case model.DefineSplit():
                return self._definition(change)
            case model.EditSplitDefinition():
                return v.CorrectTerms(
                    definition=v.DatedDefinition(change.split_id, change.definition_id),
                    weights=self._weights(change.weights),
                )
            case model.AddExpense():
                return v.Charge(
                    v.expense(change.expense_id),
                    cents(change.charge_cents),
                    change.date,
                    self._paid_by(change.paid_by),
                    self._split(change.split),
                )
            case model.EditExpenseCharge():
                return v.CorrectCharge(
                    v.expense(change.expense_id),
                    cents(change.charge_cents),
                    None if change.paid_by is None else self._paid_by(change.paid_by),
                )
            case _:
                assert_never(change)

    def _recorded_edit(self, edit: model.Edit) -> v.RecordedAction:
        return v.RecordedAction(self._action(edit.change), self._member(edit.by), edit.recorded_at)

    def canonical_edit(self, edit: v.RecordedAction) -> v.RecordedAction | UnrecordableEdit:
        """Prepare an expected edit for comparison with the recorded history.

        Valid actions use the same amounts and split terms as recorded edits. If the
        rules reject the action during conversion, keep the original edit and reason
        for the failure trace.
        """
        try:
            change = _change(edit.action)
        except model.RuleViolation as error:
            return UnrecordableEdit(edit, str(error))
        return v.RecordedAction(self._action(change), edit.recorder, edit.at)

    @cached_property
    def snapshot(self) -> Snapshot:
        """Read the current Circle's financial facts as an immutable Casebook snapshot.
        The projection is computed once per ledger and reused by later checks on that
        state.
        """
        circle = self._circle
        view = model.explore(circle)
        history = tuple(self._recorded_edit(edit) for edit in circle.history)
        recorders = {
            e.action.id: Recording(e.recorder, e.at) for e in history if isinstance(e.action, v.Pay)
        }
        payments: dict[str, PaymentFacts] = {
            p.payment_id: PaymentFacts(
                sender=self._member(p.sender),
                recipient=self._member(p.recipient),
                amount=cents(p.amount_cents),
                day=p.date,
                recording=recorders[p.payment_id],
            )
            for p in circle.payments
        }
        expenses: dict[str, ExpenseFacts] = {}
        for expense in circle.expenses:
            breakdown = view.expenses[expense.expense_id]
            agreement = breakdown.split
            if isinstance(agreement, model.DefineSplit):
                split = v.DatedDefinition(agreement.split_id, agreement.definition_id)
            else:
                split = self._weights(agreement)

            expenses[expense.expense_id] = ExpenseFacts(
                charge=cents(expense.charge_cents),
                day=expense.date,
                paid_by=self._amounts(expense.contributions),
                split=split,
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
