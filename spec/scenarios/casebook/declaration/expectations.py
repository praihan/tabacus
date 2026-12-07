"""Build a check as data. Execution reads the selected group's actual values."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import overload

from . import steps
from .amounts import Money, cents
from .vocabulary import (
    CurrentGroup,
    DatedDefinition,
    ExpenseRef,
    Member,
    Payment,
    RecordedAction,
    Transfer,
)


class GroupExpectations:
    def has_balances(self, balances: Mapping[Member, Money]) -> steps.BalancesEqual:
        return steps.BalancesEqual(frozendict(balances))

    def everyone_is_settled(self) -> steps.EveryoneSettled:
        return steps.EveryoneSettled()

    def suggests(self, *payments: Transfer) -> steps.SuggestionsEqual:
        return steps.SuggestionsEqual(payments)

    def has_history(self, *edits: RecordedAction) -> steps.HistoryEquals:
        return steps.HistoryEquals(edits)

    def has_edit_count(self, count: int) -> steps.EditCountEquals:
        return steps.EditCountEquals(count)

    def rejects(self, attempt: RecordedAction, *, because: str) -> steps.Rejects:
        return steps.Rejects(attempt, because)


@dataclass(frozen=True)
class ExpenseExpectations:
    expense: ExpenseRef

    def has_shares(self, shares: Mapping[Member, Money]) -> steps.SharesEqual:
        return steps.SharesEqual(self.expense, frozendict(shares))

    def uses_definition(self, definition: DatedDefinition) -> steps.UsesDefinition:
        return steps.UsesDefinition(self.expense, definition.id)


def _positive(amount: Money) -> int:
    if amount.cents <= 0:
        raise ValueError(
            "owes() and can_collect() require a positive amount. Use is_settled() for a zero balance."
        )
    return amount.cents


@dataclass(frozen=True)
class MemberExpectations:
    member: Member

    def owes(self, amount: Money) -> steps.BalanceEquals:
        return steps.BalanceEquals(self.member, cents(-_positive(amount)))

    def can_collect(self, amount: Money) -> steps.BalanceEquals:
        return steps.BalanceEquals(self.member, cents(_positive(amount)))

    def is_settled(self) -> steps.BalanceEquals:
        return steps.BalanceEquals(self.member, cents(0))


@dataclass(frozen=True)
class PaymentExpectations:
    payment: Payment

    def has_amount(self, amount: Money) -> steps.PaymentAmount:
        return steps.PaymentAmount(self.payment, amount)

    def was_paid_on(self, day: str) -> steps.PaymentDate:
        return steps.PaymentDate(self.payment, day)

    def was_recorded_by(self, person: Member, *, at: str | None = None) -> steps.PaymentRecorder:
        return steps.PaymentRecorder(self.payment, person, at)


@overload
def expect(subject: Member) -> MemberExpectations: ...


@overload
def expect(subject: Payment) -> PaymentExpectations: ...


@overload
def expect(subject: ExpenseRef) -> ExpenseExpectations: ...


@overload
def expect(subject: CurrentGroup) -> GroupExpectations: ...


def expect(
    subject: object,
) -> MemberExpectations | PaymentExpectations | ExpenseExpectations | GroupExpectations:
    """Select checks for a member, payment, expense reference, or the current group."""
    match subject:
        case Member():
            return MemberExpectations(subject)
        case Payment():
            return PaymentExpectations(subject)
        case ExpenseRef():
            return ExpenseExpectations(subject)
        case CurrentGroup():
            return GroupExpectations()
        case _:
            raise TypeError(
                f"expect() received {type(subject).__name__}. "
                "Pass a member, payment, expense reference, or group."
            )
