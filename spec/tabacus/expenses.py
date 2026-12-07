"""An expense records a merchant bill that a Circle shares.

- `AddExpense` records the charge, who paid it, and the agreement for sharing it.
- `EditExpenseCharge` corrects the same bill and keeps its split agreement.
- `ExpenseView` shows how much of that charge each participant covers.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace

from ._amounts import NonNegativeCents
from ._dates import CalendarDate
from ._errors import RuleViolation
from ._ids import DefinitionId, ExpenseId, MemberId, SplitId
from .splits import DefineSplit, SplitWeights, _definition_for

type ExpensePayers = MemberId | Mapping[MemberId, NonNegativeCents]


def _checked_payers(payers: ExpensePayers, charge: NonNegativeCents) -> ExpensePayers:
    if isinstance(payers, int):
        return payers
    amounts = frozendict((person, NonNegativeCents(cents)) for person, cents in payers.items())
    if not amounts:
        raise RuleViolation("A bill needs at least one payer.")
    total = sum(amounts.values())
    if total != charge:
        raise RuleViolation(
            f"Payer amounts total {total} cents. The bill charge is {charge} cents."
        )
    if len(amounts) == 1:
        return next(iter(amounts))
    return amounts


@dataclass(frozen=True)
class AddExpense:
    """An expense records one merchant bill and the agreement for sharing it.

    - Each bill has an expense ID unique within its Circle, a bill date,
      and a `NonNegativeCents` total. A bill can cost zero cents.
    - Use `split_id` for a named split. Its definition on the bill date
      supplies the weights. Use `one_off_shares` to keep weights on this bill.
    - A sole payer covers the full charge. With several payers, record the
      exact amount each paid the merchant. Those amounts add up to the charge.
    - Each payer receives credit for what they paid. Their own share, if
      any, reduces what they can collect.

    Lee pays $12 for paint. If only Ana and Bo share the cost equally, each
    owes $6 and Lee has $12 to collect. If all three share it equally, Lee
    covers $4 personally and has $8 to collect.
    """

    expense_id: ExpenseId
    date: CalendarDate
    charge_cents: NonNegativeCents
    paid_by: ExpensePayers
    split_id: SplitId | None = None
    one_off_shares: SplitWeights | None = field(default=None, kw_only=True)

    def __post_init__(self) -> None:
        if (self.split_id is None) == (self.one_off_shares is None):
            raise RuleViolation("Choose one named split or one set of one-off shares for the bill.")
        object.__setattr__(self, "paid_by", _checked_payers(self.paid_by, self.charge_cents))

    @property
    def contributions(self) -> Mapping[MemberId, NonNegativeCents]:
        """The cents each member paid toward the current charge."""
        if isinstance(self.paid_by, Mapping):
            return self.paid_by
        return frozendict({self.paid_by: self.charge_cents})

    def split_terms(
        self, definitions: Sequence[DefineSplit]
    ) -> tuple[DefinitionId | None, SplitWeights]:
        if self.one_off_shares is not None:
            return None, self.one_off_shares
        assert self.split_id is not None
        definition = _definition_for(
            definitions, self.split_id, self.date, expense_id=self.expense_id
        )
        return definition.definition_id, definition.shares


@dataclass(frozen=True)
class EditExpenseCharge:
    """Correct a bill's charge while keeping its ID, date and split agreement.

    A sole payer automatically covers the revised charge. For multiple payers,
    supply exact amounts that add up to the revised charge. A failed correction
    leaves the original bill and its history intact.
    """

    expense_id: ExpenseId
    charge_cents: NonNegativeCents
    paid_by: ExpensePayers | None = None

    def __post_init__(self) -> None:
        if self.paid_by is not None:
            object.__setattr__(self, "paid_by", _checked_payers(self.paid_by, self.charge_cents))

    def _apply_to(self, bill: AddExpense) -> AddExpense:
        return replace(
            bill,
            charge_cents=self.charge_cents,
            paid_by=bill.paid_by if self.paid_by is None else self.paid_by,
        )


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
    """A bill's breakdown shows how its split divides its cost.

    - `definition_id` identifies the split definition that supplied the
      participants and their weights. It is `None` for a one-off split.
    - `shares_cents` gives each participant's share, including a share that
      rounds to zero. The shares add up to the bill total.
    - A payment between members changes their balances. Each participant's
      share of the original purchase stays the same.
    """

    definition_id: DefinitionId | None
    shares_cents: Mapping[MemberId, int]

    def __post_init__(self) -> None:
        object.__setattr__(self, "shares_cents", frozendict(self.shares_cents))
