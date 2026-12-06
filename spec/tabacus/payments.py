"""A payment records money one Circle member has sent to another.

- Each payment counts toward the sender's and recipient's balances
  in one Circle.
- A single payment can settle amounts owed across several bills.
"""

from dataclasses import dataclass

from ._amounts import PositiveCents
from ._dates import CalendarDate
from ._errors import RuleViolation
from ._ids import MemberId, PaymentId


@dataclass(frozen=True)
class RecordPayment:
    """A payment records the portion of a transfer that counts toward the Circle.

    - Each payment has an ID unique among payments in its Circle. Its date
      is the day the money changed hands.
    - The sender and recipient are two different Circle members. Any member
      of the Circle can record the payment.
    - The amount is a `PositiveCents` value. It reflects how much
      the members intend to count toward this Circle. The sender, recipient,
      and amount can differ from a suggested payment.
    - The payment increases the sender's balance and decreases the
      recipient's balance by the same amount. If the sender pays more than
      they owe in the Circle, the excess becomes money they can collect.
    - The payment keeps its recorded amount when a later split edit changes
      either member's share of a bill.

    Lin owes Ari $18. A $10 payment leaves $8 due. If Lin hands Ari $20
    and the extra $2 is a gift, $18 counts toward the Circle and Lin is
    settled. If they intend all $20 to count, Lin has $2 to collect.
    """

    payment_id: PaymentId
    date: CalendarDate
    sender: MemberId
    recipient: MemberId
    amount_cents: PositiveCents

    def __post_init__(self) -> None:
        if self.sender == self.recipient:
            raise RuleViolation("A payment needs two distinct members.")
