"""Build a check as data. Execution reads the selected group's actual values."""

from collections.abc import Mapping
from dataclasses import dataclass
from typing import overload

from tabacus_rules.dates import CalendarDate, Instant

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
    """Checks on the selected group's balances, settlement suggestions, and history.
    Each check observes the group at the step where it is yielded.
    """

    def has_balances(self, balances: Mapping[Member, Money]) -> steps.BalancesEqual:
        """Require the complete balance for every member in the selected group. Positive
        amounts mean the member can collect, negative amounts mean they owe, and zero
        means they are settled.
        """
        return steps.BalancesEqual(frozendict(balances))

    def everyone_is_settled(self) -> steps.EveryoneSettled:
        """Require each member's individual balance to equal zero. Two opposite
        outstanding balances still fail this check.
        """
        return steps.EveryoneSettled()

    def suggests(self, *payments: Transfer) -> steps.SuggestionsEqual:
        """Require the complete settlement plan to match these transfers in order. With
        no arguments, require an empty plan.
        """
        return steps.SuggestionsEqual(payments)

    def has_history(self, *edits: RecordedAction) -> steps.HistoryEquals:
        """Require these exact edits, in acceptance order, to make up the group's entire
        history.

        Each comparison includes the action, recorder, and recording instant.
        Equivalent instants are compared in UTC. An invalid expected amount or share
        weight fails the check and appears in the trace with its reason. With no
        arguments, require an empty history.
        """
        return steps.HistoryEquals(edits)

    def has_edit_count(self, count: int) -> steps.EditCountEquals:
        """Require the group's history to contain exactly count accepted edits,
        including edits recorded during fixture setup.
        """
        return steps.EditCountEquals(count)

    def rejects(self, attempt: RecordedAction, *, because: str) -> steps.Rejects:
        """Require the group to reject this action with the exact rule message given by
        because.

        The runner tries the same action it would try for a normal action step. A
        matching rule violation passes the check. Acceptance or a different reason
        fails it. In every case the group keeps its prior state. Python errors in the
        story propagate with their usual traceback.
        """
        return steps.Rejects(attempt, because)


@dataclass(frozen=True)
class ExpenseExpectations:
    """Checks on a particular expense in the selected group. The expense must exist at the
    point where the check runs.
    """

    expense: ExpenseRef

    def has_shares(self, shares: Mapping[Member, Money]) -> steps.SharesEqual:
        """Require the expense's full breakdown to match these amounts. Include every
        participant, even one whose share rounds to zero.
        """
        return steps.SharesEqual(self.expense, frozendict(shares))

    def has_contributions(self, amounts: Mapping[Member, Money]) -> steps.ContributionsEqual:
        """Require the exact amount each payer paid the merchant for this expense."""
        return steps.ContributionsEqual(self.expense, frozendict(amounts))

    def uses_definition(self, definition: DatedDefinition) -> steps.UsesDefinition:
        """Require both the named split and its dated definition to match the expense."""
        return steps.UsesDefinition(self.expense, definition)


def _positive(amount: Money) -> int:
    if amount.cents <= 0:
        raise ValueError(
            "owes() and can_collect() require a positive amount. Use is_settled() for a zero balance."
        )
    return amount.cents


@dataclass(frozen=True)
class MemberExpectations:
    """Checks on one member's net balance in the selected group. Each check applies to
    the snapshot at its place in the story.
    """

    member: Member

    def owes(self, amount: Money) -> steps.BalanceEquals:
        """Require this member to owe exactly amount. Supply a positive amount. Use
        is_settled() for zero.
        """
        return steps.BalanceEquals(self.member, cents(-_positive(amount)))

    def can_collect(self, amount: Money) -> steps.BalanceEquals:
        """Require this member to be owed exactly amount. Supply a positive amount. Use
        is_settled() for zero.
        """
        return steps.BalanceEquals(self.member, cents(_positive(amount)))

    def is_settled(self) -> steps.BalanceEquals:
        """Require this member's net balance to be zero. Other members of the group can
        still have outstanding balances.
        """
        return steps.BalanceEquals(self.member, cents(0))


@dataclass(frozen=True)
class PaymentExpectations:
    """Checks on a payment identified by ID within the selected group. A lookup before
    the payment is recorded produces a missing-payment observation.
    """

    payment: Payment

    def has_amount(self, amount: Money) -> steps.PaymentAmount:
        """Require this payment to have the stated amount. The check reads the recorded
        transfer independently of the group's current balance.
        """
        return steps.PaymentAmount(self.payment, amount)

    def was_paid_on(self, day: CalendarDate) -> steps.PaymentDate:
        """Require the payment to have taken place on the given calendar date. The
        day comes from the payment entry.
        """
        return steps.PaymentDate(self.payment, day)

    def was_recorded_by(
        self, person: Member, *, at: Instant | None = None
    ) -> steps.PaymentRecorder:
        """Require this member to have recorded the payment. Supplying at also checks
        the recording instant. Different time-zone offsets can describe the same
        instant.
        """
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
    """Choose checks for a member, expense, payment, or the selected group.

    The subject determines which checks are available. Yield the resulting check at
    the point in the story where it should hold. In a story with named group keys,
    scope the check just as you would an action.
    """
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
