"""An expense records a merchant bill that a Circle shares.

- `AddExpense` records the charge, who paid it, and which named split applies.
- `ExpenseView` shows how much of that charge each participant covers.
"""

from collections.abc import Mapping
from dataclasses import dataclass

from ._amounts import NonNegativeCents
from ._dates import CalendarDate
from ._ids import DefinitionId, ExpenseId, MemberId, SplitId
from .splits import SplitWeights


@dataclass(frozen=True)
class AddExpense:
    """An expense represents one merchant bill paid in full by a Circle member.

    - Each bill has an expense ID unique within its Circle, a bill date,
      and a `NonNegativeCents` total. A bill can cost zero cents.
    - The bill refers to a named split. The bill date determines which
      definition applies. If members edit that definition, the bill uses
      its revised participants and shares.
    - The payer receives credit for the full charge. The payer's own share,
      if any, reduces what they can collect from this bill.

    Lee pays $12 for paint. If only Ana and Bo share the cost equally, each
    owes $6 and Lee has $12 to collect. If all three share it equally, Lee
    covers $4 personally and has $8 to collect.
    """

    expense_id: ExpenseId
    date: CalendarDate
    charge_cents: NonNegativeCents
    paid_by: MemberId
    split_id: SplitId


def _allocate(cents: NonNegativeCents, weights: SplitWeights) -> dict[MemberId, int]:
    """Divide a bill in proportion to the agreed weights and return each
    participant's share in whole cents.

    - Each participant starts with their exact portion rounded down to
      whole cents.
    - Participants with the largest fractional remainders take one extra
      cent each until the shares add up to the bill total.
    - When fractional remainders tie, the lower group-member ID comes first.

    Ana (ID 2) and Bo (ID 5) split $10.01 equally. Each exact portion is
    500.5 cents. Ana's lower ID breaks the tie, so her share is $5.01
    and Bo's is $5.00.
    """
    total_weight = sum(weights.values())
    shares: dict[MemberId, int] = {}
    remainders: dict[MemberId, int] = {}
    for member, weight in weights.items():
        shares[member], remainders[member] = divmod(cents * weight, total_weight)
    order = sorted(weights, key=lambda member: (-remainders[member], member))
    for member in order[: cents - sum(shares.values())]:
        shares[member] += 1
    return shares


@dataclass(frozen=True)
class ExpenseView:
    """A bill's breakdown shows how the named split divides its cost.

    - `definition_id` identifies the split definition that supplied the
      participants and their weights.
    - `shares_cents` gives each participant's share, including a share that
      rounds to zero. The shares add up to the bill total.
    - A payment between members changes their balances. Each participant's
      share of the original purchase stays the same.
    """

    definition_id: DefinitionId
    shares_cents: Mapping[MemberId, int]

    def __post_init__(self) -> None:
        object.__setattr__(self, "shares_cents", frozendict(self.shares_cents))
