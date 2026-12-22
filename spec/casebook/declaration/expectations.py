"""Describe the outcomes a story expects from the selected Circle.

    Check     Compare a value with the current snapshot.
    Rejects   Try an edit and compare the rejection reason.

Balance, share and contribution mappings must match by member and
amount, including zero entries. Mapping order is immaterial. The order
of suggested payments and the order of edits in history both matter.

A missing subject fails the check, even when the expected value is
zero. See execution/observations.py for how each check is resolved.
"""

from dataclasses import dataclass

from tabacus_rules.dates import CalendarDate, Instant
from tabacus_rules.payments import PaymentKind

from .amounts import Money
lazy from .actions import RecordedAction
lazy from .vocabulary import (
    AmountsByMember,
    DatedDefinition,
    ExpenseRef,
    Member,
    Payment,
    SuggestedPayment,
)


@dataclass(frozen=True)
class BalanceEquals:
    """Check a signed balance. Debt is negative, credit is positive and zero means settled."""

    member: Member
    amount: Money


@dataclass(frozen=True)
class BalancesEqual:
    """Compare every member's signed balance. Missing or extra members fail the check."""

    amounts: AmountsByMember


@dataclass(frozen=True)
class EveryoneSettled:
    """Require a zero balance for every member."""


@dataclass(frozen=True)
class SuggestionsEqual:
    """Compare the complete settlement plan in order. An empty tuple expects no suggestions."""

    suggestions: tuple[SuggestedPayment, ...]


@dataclass(frozen=True)
class HistoryEquals:
    """Compare normalized edits in acceptance order, including recorder and recording instant."""

    actions: tuple[RecordedAction, ...]


def _validate_count(count: int, subject: str) -> None:
    # Python compares True equal to 1 and False equal to 0.
    if type(count) is not int:
        raise TypeError(f"Supply a whole number of {subject}s.")
    if count < 0:
        raise ValueError(f"{subject.capitalize()} count cannot be negative.")


@dataclass(frozen=True)
class EditCountEquals:
    """Count committed edits, including fixture history."""

    count: int

    def __post_init__(self) -> None:
        _validate_count(self.count, "edit")


@dataclass(frozen=True)
class Deleted:
    """Check that a known entry has been deleted in the selected Circle."""

    entry: ExpenseRef | Payment | DatedDefinition


@dataclass(frozen=True)
class ExpenseDate:
    """Check the date assigned to the expense in the current snapshot."""

    expense: ExpenseRef
    day: CalendarDate


@dataclass(frozen=True)
class SharesEqual:
    """Check the amount allocated to each participant in the expense split."""

    expense: ExpenseRef
    amounts: AmountsByMember


@dataclass(frozen=True)
class ContributionsEqual:
    """Check each member's signed contribution to the final cost."""

    expense: ExpenseRef
    amounts: AmountsByMember


@dataclass(frozen=True)
class UsesDefinition:
    """Match the split and definition IDs. Equal weights alone cannot satisfy this check."""

    expense: ExpenseRef
    definition: DatedDefinition


@dataclass(frozen=True)
class PaymentCountEquals:
    """Count current payments matching all supplied filters.

    With recorded_after, skip through the named payment in original
    acceptance order before applying sender and recipient filters.
    """

    count: int
    sender: Member | None
    recipient: Member | None
    recorded_after: Payment | None

    def __post_init__(self) -> None:
        _validate_count(self.count, "payment")


@dataclass(frozen=True)
class PaymentTotalEquals:
    """Sum applied amounts using PaymentCountEquals filters. Both directions add to the total."""

    amount: Money
    sender: Member | None
    recipient: Member | None
    recorded_after: Payment | None


@dataclass(frozen=True)
class PaymentAmount:
    """Check the amount of the payment applied to this Circle."""

    payment: Payment
    amount: Money


@dataclass(frozen=True)
class PaymentKindEquals:
    """Check the kind recorded on a payment."""

    payment: Payment
    kind: PaymentKind


@dataclass(frozen=True)
class PaymentNote:
    """Compare the member's note, including the absence of a note."""

    payment: Payment
    note: str | None


@dataclass(frozen=True)
class PaymentDate:
    """Check the day of the transfer, agreement or debt forgiveness."""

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
    """Require a rule violation with the exact message in because.

    The trial preserves the original snapshot even if the Circle
    unexpectedly accepts the edit.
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
    | Deleted
    | ExpenseDate
    | SharesEqual
    | ContributionsEqual
    | UsesDefinition
    | PaymentCountEquals
    | PaymentTotalEquals
    | PaymentAmount
    | PaymentKindEquals
    | PaymentNote
    | PaymentDate
    | PaymentRecorder
    | PaymentRecording
)
"""A read-only comparison for expect(). Rejection trials belong to the attempted action."""
