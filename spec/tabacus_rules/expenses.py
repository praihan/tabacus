"""An expense records a final cost, signed contributions, and a split agreement.

Contributions say how much each member put toward the expense. Shares
say how much each member should cover. Both must total the final cost.
For example, a fully refunded bill can have contributions of −$10 and
+$10 even though the cost and every share are zero.

Related design

- [Recording expenses](../design/expenses.md#recording)
- [Correcting expenses](../design/expenses.md#corrections)
- [Proportional and exact splits](../design/splits.md#methods)
- [Rounding proportional shares](../design/splits.md#rounding)
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace

from ._amounts import NonNegativeCents, SignedCents
from ._errors import RuleViolation
from .dates import CalendarDate
from .ids import ExpenseId, MemberId, SplitId
from .splits import DefineSplit, ExactShares, SplitWeights, _definition_for

type ExpenseSplit = SplitId | SplitWeights | ExactShares
"""A named agreement or the weights or exact amounts saved on one expense."""

type ResolvedSplit = DefineSplit | SplitWeights | ExactShares
"""The applicable dated definition or the expense's own agreement."""

type ExpenseContributions = MemberId | Mapping[MemberId, SignedCents]
"""A member covering the entire cost or each member's signed contribution in cents."""


def _checked_contributions(
    contributions: ExpenseContributions, cost: NonNegativeCents
) -> ExpenseContributions:
    """Freeze the amounts and normalize a single contribution to its member ID."""
    if isinstance(contributions, int):
        return contributions
    amounts = frozendict((member, SignedCents(cents)) for member, cents in contributions.items())
    if not amounts:
        raise RuleViolation("An expense needs at least one contribution.")
    total = sum(amounts.values())
    if total != cost:
        raise RuleViolation(f"Contributions total {total} cents. The final cost is {cost} cents.")

    # A sole contributor automatically covers later cost changes.
    if len(amounts) == 1:
        return next(iter(amounts))
    return amounts


@dataclass(frozen=True)
class AddExpense:
    """Record a shared expense with a Circle-local ID, date, and final cost in cents.

    Pass one member to cover the full cost or signed amounts that sum to it.
    The split can include members who made no contribution and vice versa.

    Pass a SplitId to use the named definition effective on the expense date.
    For a one-off split, pass SplitWeights to divide the cost proportionally
    or ExactShares to specify each participant's nonnegative amount in cents.
    """

    expense_id: ExpenseId
    date: CalendarDate
    cost_cents: NonNegativeCents
    contributions: ExpenseContributions
    split: ExpenseSplit

    def __post_init__(self) -> None:
        object.__setattr__(self, "cost_cents", NonNegativeCents(self.cost_cents))
        amounts = _checked_contributions(self.contributions, self.cost_cents)
        object.__setattr__(self, "contributions", amounts)
        if isinstance(self.split, ExactShares):
            total = sum(self.split.amounts.values())
            if total != self.cost_cents:
                raise RuleViolation(
                    f"Exact shares total {total} cents. The final cost is {self.cost_cents} cents."
                )

    @property
    def contributions_cents(self) -> Mapping[MemberId, SignedCents]:
        """Expand a sole contributor to the current cost. Keep all explicit amounts, including zero."""
        if isinstance(self.contributions, Mapping):
            return self.contributions
        return frozendict({self.contributions: SignedCents(int(self.cost_cents))})

    def resolve_split(self, definitions: Sequence[DefineSplit]) -> ResolvedSplit:
        """Return the dated definition or one-off agreement used by this expense.

        For a named split, choose its latest definition effective on or before that
        date. If none applies, RuleViolation identifies the expense, split, and date.
        A one-off split keeps its original weights or exact amounts.

        >>> from datetime import date
        >>> from tabacus_rules import AddExpense, CalendarDate, DefineSplit, DefinitionId
        >>> from tabacus_rules import ExpenseId, MemberId, NonNegativeCents, ShareWeight
        >>> from tabacus_rules import SplitId, SplitWeights
        >>> jo, maya = MemberId(1), MemberId(2)
        >>> rent = SplitId("rent")
        >>> may, june = CalendarDate(date(2026, 5, 1)), CalendarDate(date(2026, 6, 1))
        >>> solo = SplitWeights({maya: ShareWeight(1)})
        >>> equal = SplitWeights({maya: ShareWeight(1), jo: ShareWeight(1)})
        >>> first = DefineSplit(rent, DefinitionId("may"), may, solo)
        >>> next_terms = DefineSplit(rent, DefinitionId("june"), june, equal)
        >>> expense = AddExpense(ExpenseId("studio"), june, NonNegativeCents(9000), maya, rent)
        >>> expense.resolve_split((next_terms, first)) == next_terms
        True
        """
        if isinstance(self.split, (SplitWeights, ExactShares)):
            return self.split
        return _definition_for(definitions, self.split, self.date, expense_id=self.expense_id)


@dataclass(frozen=True)
class EditExpense:
    """Revise an expense in one edit, keeping its ID, date, and recorded payments.

    Omit contributions or split to keep the corresponding agreement. A sole
    contributor covers the new cost automatically. With multiple contributors,
    a change in cost requires revised amounts, including any negative amounts.

    Proportional shares recalculate. Exact shares must total the revised cost.
    Replacing the split affects only this expense.
    """

    expense_id: ExpenseId
    cost_cents: NonNegativeCents
    contributions: ExpenseContributions | None = None
    split: ExpenseSplit | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "cost_cents", NonNegativeCents(self.cost_cents))
        if self.contributions is not None:
            amounts = _checked_contributions(self.contributions, self.cost_cents)
            object.__setattr__(self, "contributions", amounts)

    def _apply_to(self, bill: AddExpense) -> AddExpense:
        return replace(
            bill,
            cost_cents=self.cost_cents,
            contributions=bill.contributions if self.contributions is None else self.contributions,
            split=bill.split if self.split is None else self.split,
        )


def _allocate(cents: NonNegativeCents, weights: SplitWeights) -> dict[MemberId, int]:
    """Allocate the final cost in whole cents using the agreed weights.

    Round each exact share down, then give the remaining cents to the largest
    fractional remainders. Break equal remainders by ascending group-member ID.
    Return a share for every participant, including those allocated zero.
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
    """One expense's allocated shares in this snapshot.

    The shares add up to the final cost. Payments between members
    leave this breakdown intact.
    """

    split: ResolvedSplit
    """The dated definition in effect on the expense date, or the expense's one-off split."""

    shares_cents: Mapping[MemberId, int]
    """Includes every participant, even one whose share is zero."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "shares_cents", frozendict(self.shares_cents))
