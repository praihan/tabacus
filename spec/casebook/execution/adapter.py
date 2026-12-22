"""Translate between Casebook declarations and the Tabacus reference model.

    Casebook                                  tabacus_rules

    RecordedAction.action ── _to_change() ──► Change
                                                │
                                        Circle.with_change()
                                                │
    Accepted.edit ◄──── _recorded_edit() ───────┤
    Snapshot ◄───────── ledger and explore() ───┘

The reference model validates changes, calculates financial outcomes
and normalizes accepted edits. Casebook translates those results back
into its own vocabulary.

Normalization can change how an action is represented. For example,
consider a $10 expense with a single payer.

    Declaration       contributions={jo: dollars(10)}
    Accepted edit     contributions=jo
    Expense facts     contributions={jo: dollars(10)}

Expected changes undergo the same normalization so equivalent
declarations compare consistently with recorded changes.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from functools import cached_property
from typing import assert_never

import tabacus_rules as model

from ..declaration import actions
from ..declaration import vocabulary as v
from ..declaration.amounts import cents
from ..results import (
    Accepted,
    ExpenseFacts,
    History,
    PaymentFacts,
    Recording,
    Rejected,
    Snapshot,
    UnrecordableEdit,
)


def _to_split_weights(weights: Mapping[v.Member, int]) -> model.SplitWeights:
    return model.SplitWeights(
        {model.MemberId(m.id): model.ShareWeight(w) for m, w in weights.items()}
    )


def _to_contributions(contributions: v.Contributions) -> model.ExpenseContributions:
    if isinstance(contributions, v.Member):
        return model.MemberId(contributions.id)
    return {
        model.MemberId(member.id): model.SignedCents(amount.cents)
        for member, amount in contributions.items()
    }


def _to_split(split: v.SplitAgreement) -> model.ExpenseSplit:
    match split:
        case v.NamedSplit():
            return split.id
        case v.ExactShares():
            return model.ExactShares(
                {
                    model.MemberId(member.id): model.NonNegativeCents(amount.cents)
                    for member, amount in split.amounts.items()
                }
            )
        case frozendict():
            return _to_split_weights(split)
        case _:
            assert_never(split)


def _to_change(action: actions.Action) -> model.Change:
    match action:
        case actions.Pay():
            return model.RecordPayment(
                model.PaymentId(action.id),
                action.on,
                model.MemberId(action.sender.id),
                model.MemberId(action.recipient.id),
                model.PositiveCents(action.amount.cents),
                kind=action.kind,
                note=action.note,
            )
        case actions.CorrectPayment():
            return model.EditPayment(
                model.PaymentId(action.payment.id),
                None if action.amount is None else model.PositiveCents(action.amount.cents),
                sender=None if action.sender is None else model.MemberId(action.sender.id),
                recipient=None if action.recipient is None else model.MemberId(action.recipient.id),
                date=action.on,
                kind=action.kind,
                note=action.note,
            )
        case actions.Delete(entry):
            match entry:
                case v.Payment():
                    return model.DeletePayment(model.PaymentId(entry.id))
                case v.ExpenseRef():
                    return model.DeleteExpense(model.ExpenseId(entry.id))
                case v.DatedDefinition():
                    return model.DeleteSplitDefinition(entry.split_id, entry.id)
                case _:
                    assert_never(entry)
        case actions.DefineTerms():
            return model.DefineSplit(
                action.definition.split_id,
                action.definition.id,
                action.on,
                _to_split_weights(action.weights),
            )
        case actions.CorrectTerms():
            return model.EditSplitDefinition(
                split_id=action.definition.split_id,
                definition_id=action.definition.id,
                weights=None if action.weights is None else _to_split_weights(action.weights),
                effective_on=action.on,
            )
        case actions.Charge():
            return model.AddExpense(
                model.ExpenseId(action.expense.id),
                action.on,
                model.NonNegativeCents(action.amount.cents),
                _to_contributions(action.contributions),
                split=_to_split(action.split),
            )
        case actions.CorrectExpense():
            return model.EditExpense(
                model.ExpenseId(action.expense.id),
                None if action.amount is None else model.NonNegativeCents(action.amount.cents),
                None if action.contributions is None else _to_contributions(action.contributions),
                split=None if action.split is None else _to_split(action.split),
                date=action.on,
            )
        case _:
            assert_never(action)


@dataclass(frozen=True)
class CircleAdapter:
    """Expose one immutable Tabacus Circle in Casebook's vocabulary.

    Each adapter owns one Circle state and its corresponding snapshot.
    Advancing the ledger creates a new adapter, preserving earlier ones.
    """

    _circle: model.Circle

    @classmethod
    def create(cls, start: v.CircleSpec) -> CircleAdapter:
        """Start with the declared members, zero balances and an empty history."""
        return cls(
            model.Circle.create(start.name, {model.MemberId(m.id): m.name for m in start.members})
        )

    def validate_focus_member(self, member: v.Member) -> None:
        """Check the author's choice of member without calculating balances."""
        if model.MemberId(member.id) not in self._circle.members:
            raise ValueError(f"Focus member {member.name} does not belong to {self._circle.name}.")

    def attempt(self, action: actions.RecordedAction) -> tuple[CircleAdapter, Accepted | Rejected]:
        """Attempt an action and return the candidate adapter and observation.

        Acceptance returns a new adapter and the normalized edit.
        A rule violation returns this adapter and the rejection reason.

        The runner decides whether to commit the candidate.
        """
        try:
            successor = self._circle.with_change(
                _to_change(action.action),
                by=model.MemberId(action.recorder.id),
                recorded_at=action.at,
            )
        except model.RuleViolation as error:
            return self, Rejected(str(error))

        candidate = CircleAdapter(successor)
        return candidate, Accepted(candidate._recorded_edit(successor.history[-1]))

    def _member(self, id: model.MemberId) -> v.Member:
        # An expected change can name someone outside this group.
        return v.Member(id, self._circle.members.get(id, str(id)))

    def _weights(self, weights: model.SplitWeights) -> v.ShareWeights:
        return frozendict((self._member(m), int(w)) for m, w in weights.items())

    def _amounts(self, amounts: Mapping[model.MemberId, int]) -> v.AmountsByMember:
        return frozendict((self._member(m), cents(a)) for m, a in amounts.items())

    def _contributions(self, value: model.ExpenseContributions) -> v.Contributions:
        if isinstance(value, Mapping):
            return self._amounts(value)
        return self._member(value)

    def _one_off(
        self, split: model.SplitWeights | model.ExactShares
    ) -> v.ShareWeights | v.ExactShares:
        if isinstance(split, model.ExactShares):
            return v.ExactShares(self._amounts(split.amounts))
        return self._weights(split)

    def _split(self, split: model.ExpenseSplit) -> v.SplitAgreement:
        if isinstance(split, (model.SplitWeights, model.ExactShares)):
            return self._one_off(split)
        return v.NamedSplit(split)

    def _definition(self, terms: model.DefineSplit) -> actions.DefineTerms:
        return actions.DefineTerms(
            definition=v.DatedDefinition(split_id=terms.split_id, id=terms.definition_id),
            on=terms.effective_on,
            weights=self._weights(terms.weights),
        )

    def _to_action(self, change: model.Change) -> actions.Action:
        match change:
            case model.RecordPayment():
                return actions.Pay(
                    change.payment_id,
                    self._member(change.sender),
                    self._member(change.recipient),
                    cents(change.amount_cents),
                    change.date,
                    kind=change.kind,
                    note=change.note,
                )
            case model.EditPayment():
                return actions.CorrectPayment(
                    v.payment(change.payment_id),
                    None if change.amount_cents is None else cents(change.amount_cents),
                    sender=None if change.sender is None else self._member(change.sender),
                    recipient=None if change.recipient is None else self._member(change.recipient),
                    on=change.date,
                    kind=change.kind,
                    note=change.note,
                )
            case model.DeletePayment():
                return actions.Delete(v.payment(change.payment_id))
            case model.DeleteExpense():
                return actions.Delete(v.expense(change.expense_id))
            case model.DeleteSplitDefinition():
                return actions.Delete(v.DatedDefinition(change.split_id, change.definition_id))
            case model.DefineSplit():
                return self._definition(change)
            case model.EditSplitDefinition():
                return actions.CorrectTerms(
                    definition=v.DatedDefinition(change.split_id, change.definition_id),
                    weights=None if change.weights is None else self._weights(change.weights),
                    on=change.effective_on,
                )
            case model.AddExpense():
                return actions.Charge(
                    v.expense(change.expense_id),
                    cents(change.cost_cents),
                    change.date,
                    self._contributions(change.contributions),
                    self._split(change.split),
                )
            case model.EditExpense():
                return actions.CorrectExpense(
                    v.expense(change.expense_id),
                    None if change.cost_cents is None else cents(change.cost_cents),
                    None
                    if change.contributions is None
                    else self._contributions(change.contributions),
                    split=None if change.split is None else self._split(change.split),
                    on=change.date,
                )
            case _:
                assert_never(change)

    def _recorded_edit(self, edit: model.Edit) -> actions.RecordedAction:
        return actions.RecordedAction(
            self._to_action(edit.change), self._member(edit.by), edit.recorded_at
        )

    def canonical_edit(
        self, edit: actions.RecordedAction
    ) -> actions.RecordedAction | UnrecordableEdit:
        """Normalize an expected edit for comparison with recorded history.

        Convert the action through the reference model's change types
        without applying it to the Circle.

        A rule violation during conversion produces UnrecordableEdit,
        preserving the declaration and reason for the failure trace.
        Successful conversion does not guarantee that the Circle would
        accept the edit.
        """
        try:
            change = _to_change(edit.action)
        except model.RuleViolation as error:
            return UnrecordableEdit(edit, str(error))
        return actions.RecordedAction(self._to_action(change), edit.recorder, edit.at)

    def _payment_facts(self, history: History) -> frozendict[str, PaymentFacts]:
        # Corrections change the current payment, never who first recorded it.
        recordings = {
            edit.action.id: Recording(edit.recorder, edit.at)
            for edit in history
            if isinstance(edit.action, actions.Pay)
        }
        payments: dict[str, PaymentFacts] = {
            p.payment_id: PaymentFacts(
                self._member(p.sender),
                self._member(p.recipient),
                cents(p.amount_cents),
                p.date,
                recordings[p.payment_id],
                p.kind,
                p.note,
            )
            for p in self._circle.payments
        }
        return frozendict(payments)

    def _expense_facts(
        self, breakdowns: Mapping[model.ExpenseId, model.ExpenseView]
    ) -> frozendict[str, ExpenseFacts]:
        expenses: dict[str, ExpenseFacts] = {}
        for expense in self._circle.expenses:
            breakdown = breakdowns[expense.expense_id]
            match breakdown.split:
                case model.DefineSplit(split_id, definition_id):
                    split = v.DatedDefinition(split_id, definition_id)
                case model.SplitWeights() | model.ExactShares():
                    split = self._one_off(breakdown.split)
                case _:
                    assert_never(breakdown.split)

            expenses[expense.expense_id] = ExpenseFacts(
                cost=cents(expense.cost_cents),
                day=expense.date,
                contributions=self._amounts(expense.contributions_cents),
                split=split,
                shares=self._amounts(breakdown.shares_cents),
            )
        return frozendict(expenses)

    @cached_property
    def snapshot(self) -> Snapshot:
        """Present the current Circle as an immutable Casebook snapshot.

        Read accepted edits from the ledger and calculated balances,
        shares and suggestions from the reference model's explore().

        All attempts and checks referring to this state share the snapshot
        calculated on first access, even when inspected after the run.
        """
        circle = self._circle
        view = model.explore(circle)
        history = tuple(self._recorded_edit(edit) for edit in circle.history)
        suggestions = tuple(
            v.SuggestedPayment(
                self._member(t.sender), self._member(t.recipient), cents(t.amount_cents)
            )
            for t in view.suggested_payments
        )
        return Snapshot(
            name=circle.name,
            balances=self._amounts(view.balances_cents),
            definitions=tuple(self._definition(d) for d in circle.definitions),
            expenses=self._expense_facts(view.expenses),
            payments=self._payment_facts(history),
            suggestions=suggestions,
            history=history,
        )
