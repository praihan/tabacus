"""A payment records what two members agree to count as paid in one Circle.

An ordinary payment can reflect a transfer or an agreement to settle debts
across groups. Each Circle records its own amount and settles independently.

Related design

- [Recording payments](../design/payments.md#recording)
- [Debt forgiveness](../design/payments.md#debt-forgiveness)
- [Payment amounts](../design/payments.md#amounts)
- [Duplicate payments](../design/payments.md#duplicates)
"""

from dataclasses import KW_ONLY, dataclass
from enum import Enum, auto

from ._amounts import PositiveCents
from ._errors import RuleViolation
from .dates import CalendarDate
from .ids import MemberId, PaymentId


class PaymentKind(Enum):
    """Distinguish forgiveness in payment history and balance breakdowns."""

    ORDINARY = auto()
    FORGIVENESS = auto()


@dataclass(frozen=True)
class RecordPayment:
    """Record a fixed amount that counts as paid by the sender to the recipient.

    Any Circle member can record the payment. For forgiveness, the sender
    is the member whose debt is forgiven and the recipient forgives it.
    The app limits the amount when the member chooses Forgive debt.

    Both kinds increase the sender's balance and decrease the recipient's
    balance by the same amount. Expense and split corrections preserve it.

    If Jo owes Maya $18 and hands her $20, record $18 if the extra $2 was a gift.
    If all $20 counts toward the Circle, Jo has $2 to collect.
    """

    payment_id: PaymentId
    date: CalendarDate
    """The day the transfer took place or the agreement took effect."""

    sender: MemberId
    recipient: MemberId
    amount_cents: PositiveCents
    """The amount the members agree to count toward this Circle."""

    _: KW_ONLY
    kind: PaymentKind = PaymentKind.ORDINARY
    note: str | None = None
    """An optional explanation supplied by the member recording the payment."""

    def __post_init__(self) -> None:
        if self.sender == self.recipient:
            raise RuleViolation("A payment needs two distinct members.")
