"""Immutable comparisons and expected rejections declared by Casebook subjects."""

from dataclasses import dataclass
from typing import TYPE_CHECKING

from tabacus_rules.dates import CalendarDate, Instant

from .amounts import Money

if TYPE_CHECKING:
    from .actions import RecordedAction
    from .vocabulary import (
        AmountsByMember,
        DatedDefinition,
        ExpenseRef,
        Member,
        Payment,
        Transfer,
    )


@dataclass(frozen=True)
class BalanceEquals:
    """Check one member's signed net balance. A debt is negative, money to collect is
    positive, and a settled balance is zero.
    """

    member: Member
    amount: Money


@dataclass(frozen=True)
class BalancesEqual:
    """Compare the full map of members and signed balances. An omitted member or an
    extra member makes the check fail.
    """

    amounts: AmountsByMember


@dataclass(frozen=True)
class EveryoneSettled:
    """Check that each member of the selected group has a zero balance."""


@dataclass(frozen=True)
class SuggestionsEqual:
    """Compare the entire ordered list of suggested transfers. An empty tuple expects a
    settled plan with no payments to suggest.
    """

    transfers: tuple[Transfer, ...]


@dataclass(frozen=True)
class HistoryEquals:
    """Compare all accepted edits in order, including recorder and instant. The
    expectation's actions are normalized for comparison with the stored history.
    """

    actions: tuple[RecordedAction, ...]


def _validate_count(count: int, subject: str) -> None:
    # Python compares True equal to 1 and False equal to 0.
    if type(count) is not int:
        raise TypeError(f"Supply a whole number of {subject}s.")
    if count < 0:
        raise ValueError(f"{subject.capitalize()} count cannot be negative.")


@dataclass(frozen=True)
class EditCountEquals:
    """Check the number of accepted edits in the selected group, counting its fixture
    history.
    """

    count: int

    def __post_init__(self) -> None:
        _validate_count(self.count, "edit")


@dataclass(frozen=True)
class SharesEqual:
    """Compare every participant's allocated amount for one expense. The amounts are the
    result of applying the expense's split.
    """

    expense: ExpenseRef
    amounts: AmountsByMember


@dataclass(frozen=True)
class ContributionsEqual:
    """Compare the complete payer allocation for one expense, including zero contributions."""

    expense: ExpenseRef
    amounts: AmountsByMember


@dataclass(frozen=True)
class UsesDefinition:
    """Check the named split and dated definition that supplied the expense's weights."""

    expense: ExpenseRef
    definition: DatedDefinition


@dataclass(frozen=True)
class PaymentCountEquals:
    """Count accepted payments matching both member filters after an optional payment."""

    count: int
    sender: Member | None
    recipient: Member | None
    after: Payment | None

    def __post_init__(self) -> None:
        _validate_count(self.count, "payment")


@dataclass(frozen=True)
class PaymentTotalEquals:
    """Sum matching payments in whole cents, counting both directions positively."""

    amount: Money
    sender: Member | None
    recipient: Member | None
    after: Payment | None


@dataclass(frozen=True)
class PaymentAmount:
    """Check the amount that was recorded for the referenced payment."""

    payment: Payment
    amount: Money


@dataclass(frozen=True)
class PaymentDate:
    """Check the calendar date when the referenced payment took place."""

    payment: Payment
    day: CalendarDate


@dataclass(frozen=True)
class PaymentRecorder:
    """Check who recorded the payment, regardless of the recording instant."""

    payment: Payment
    member: Member


@dataclass(frozen=True)
class PaymentRecording:
    """Check the recorder and recording instant together in one verdict."""

    payment: Payment
    member: Member
    at: Instant


@dataclass(frozen=True)
class Rejects:
    """Try an action as an expectation. The verdict passes only for a rule violation
    with the exact reason in because. The group keeps the state it had before the
    trial.
    """

    attempt: RecordedAction
    because: str


type Check = (
    BalanceEquals
    | BalancesEqual
    | EveryoneSettled
    | SuggestionsEqual
    | HistoryEquals
    | EditCountEquals
    | SharesEqual
    | ContributionsEqual
    | UsesDefinition
    | PaymentCountEquals
    | PaymentTotalEquals
    | PaymentAmount
    | PaymentDate
    | PaymentRecorder
    | PaymentRecording
)
"""An expectation that reads a value in the current group and compares it with an expected value."""
