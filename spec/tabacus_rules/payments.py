"""A payment records an amount counted as paid by one member to another in a Circle.

For an ordinary payment, the sender and recipient agree on the applied
amount. For forgiveness, the member giving up credit decides how much to
forgive without needing the other member's agreement.

An ordinary payment can reflect a transfer or an agreement to settle debts
across groups. Each Circle records its own amount and settles independently.

Related design

- [Recording payments](../design/payments.md#recording)
- [Debt forgiveness](../design/payments.md#debt-forgiveness)
- [Payment corrections](../design/payments.md#corrections)
- [Payment amounts](../design/payments.md#amounts)
- [Duplicate payments](../design/payments.md#duplicates)
"""

from dataclasses import KW_ONLY, dataclass, replace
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
    At recording time, even for an earlier decision, the Circle rejects
    forgiveness above the sender's debt or the recipient's credit.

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
        object.__setattr__(self, "amount_cents", PositiveCents(self.amount_cents))
        if self.sender == self.recipient:
            raise RuleViolation("A payment needs two distinct members.")

    def _requires_forgiveness_check(self, previous: RecordPayment | None) -> bool:
        """A note or date edit preserves accepted forgiveness even if balances have changed."""
        if self.kind is PaymentKind.ORDINARY:
            return False
        return (
            previous is None
            or previous.kind != self.kind
            or previous.sender != self.sender
            or previous.recipient != self.recipient
            or previous.amount_cents != self.amount_cents
        )


KEEP_NOTE = sentinel("KEEP_NOTE")


@dataclass(frozen=True)
class EditPayment:
    """Correct a payment in place. Omitted fields keep their values. Pass note=None to clear it.

    A change to the amount, parties or kind resulting in forgiveness checks
    the current limit with the old payment excluded. A date or note alone
    never reopens that check.
    """

    payment_id: PaymentId
    amount_cents: PositiveCents | None = None
    _: KW_ONLY
    sender: MemberId | None = None
    recipient: MemberId | None = None
    date: CalendarDate | None = None
    kind: PaymentKind | None = None
    note: str | None | KEEP_NOTE = KEEP_NOTE

    def __post_init__(self) -> None:
        fields = (self.amount_cents, self.sender, self.recipient, self.date, self.kind)
        if self.note is KEEP_NOTE and all(v is None for v in fields):
            raise RuleViolation("A payment correction needs at least one field.")
        if self.amount_cents is not None:
            object.__setattr__(self, "amount_cents", PositiveCents(self.amount_cents))

    def _apply_to(self, payment: RecordPayment) -> RecordPayment:
        return replace(
            payment,
            amount_cents=payment.amount_cents if self.amount_cents is None else self.amount_cents,
            sender=payment.sender if self.sender is None else self.sender,
            recipient=payment.recipient if self.recipient is None else self.recipient,
            date=payment.date if self.date is None else self.date,
            kind=payment.kind if self.kind is None else self.kind,
            note=payment.note if self.note is KEEP_NOTE else self.note,
        )


@dataclass(frozen=True)
class DeletePayment:
    """Remove a payment or forgiveness from balances, preserving its history and ID."""

    payment_id: PaymentId
