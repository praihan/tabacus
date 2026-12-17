"""A payment records money that changed hands between two members in one Circle.

It counts toward their balances in that Circle. One payment can cover the cost
of several expenses.
"""

from dataclasses import dataclass

from ._errors import RuleViolation
lazy from ._amounts import PositiveCents
lazy from .dates import CalendarDate
lazy from .ids import MemberId, PaymentId


@dataclass(frozen=True)
class RecordPayment:
    """Record how much of a transfer between distinct members counts toward this Circle.

    Any Circle member can record the payment.
    The positive amount increases the sender's balance and decreases the recipient's
    balance by the same number of cents. The actual transfer can differ from a
    suggestion. Later corrections to expenses or splits preserve the payment.

    If Jo owes Maya $18 and hands her $20, record $18 if the extra $2 was a gift.
    If all $20 counts toward the Circle, Jo has $2 to collect.
    """

    payment_id: PaymentId
    date: CalendarDate
    """The calendar day the money changed hands."""

    sender: MemberId
    recipient: MemberId
    amount_cents: PositiveCents
    """The portion of the transfer the members intend to count toward this Circle."""

    def __post_init__(self) -> None:
        if self.sender == self.recipient:
            raise RuleViolation("A payment needs two distinct members.")
