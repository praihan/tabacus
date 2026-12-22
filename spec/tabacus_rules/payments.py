"""A payment records an amount counted as paid by one member to another in a Circle.

For an ordinary payment, the sender and recipient agree on the applied
amount. For forgiveness, the member giving up credit decides how much to
forgive without needing the other member's agreement.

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

    Any Circle member can record the payment on behalf of the parties.
    For forgiveness, the sender is the member whose debt is forgiven
    and the recipient is the member who decided to forgive it.
    The app limits the amount when the member chooses Forgive debt.

    Both kinds increase the sender's balance and decrease the recipient's
    balance by the same amount. Expense and split corrections preserve it.

    If Jo owes Maya $18 and hands her $20, record $18 if the extra $2 was a gift.
    If all $20 counts toward the Circle, Jo has $2 to collect.
    """

    payment_id: PaymentId
    date: CalendarDate
    """The day the transfer took place, the agreement took effect or the debt was forgiven."""

    sender: MemberId
    recipient: MemberId
    amount_cents: PositiveCents
    """The amount in whole cents that counts toward this Circle's balances."""

    _: KW_ONLY
    kind: PaymentKind = PaymentKind.ORDINARY
    note: str | None = None
    """An optional explanation supplied by the member recording the payment."""

    def __post_init__(self) -> None:
        if self.sender == self.recipient:
            raise RuleViolation("A payment needs two distinct members.")
