"""An expense records the merchant charge, payer contributions, and split agreement.

Contributions say who covered the charge. Shares say who bears the cost.
A Circle member can pay for an expense without taking a share of it.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from typing import assert_never

from ._amounts import NonNegativeCents
from ._errors import RuleViolation
from .ids import ExpenseId, MemberId, SplitId
from .splits import DefineSplit, SplitWeights, _definition_for
lazy from .dates import CalendarDate

type ExpensePayers = MemberId | Mapping[MemberId, NonNegativeCents]
"""One member who covers the full charge, or a mapping from payers to the exact cents each
contributed.
"""


def _checked_payers(payers: ExpensePayers, charge: NonNegativeCents) -> ExpensePayers:
    match payers:
        case int():
            return payers
        case Mapping():
            amounts = frozendict(
                (person, NonNegativeCents(cents)) for person, cents in payers.items()
            )
        case _:
            assert_never(payers)
    if not amounts:
        raise RuleViolation("An expense needs at least one payer.")
    total = sum(amounts.values())
    if total != charge:
        raise RuleViolation(
            f"Payer amounts total {total} cents. The expense charge is {charge} cents."
        )
    if len(amounts) == 1:
        return next(iter(amounts))
    return amounts


@dataclass(frozen=True)
class AddExpense:
    """Record a shared expense with a Circle-local ID, calendar date, and charge in cents.

    Pass a SplitId to use the named definition effective on the expense date.
    Pass SplitWeights for a one-off agreement whose weights stay with the expense.

    A sole payer covers the full charge. Exact contributions from several payers
    must add up to the charge. A charge of zero is valid. Each payer gets credit
    for their contribution even if they have no share.
    """

    expense_id: ExpenseId
    date: CalendarDate
    charge_cents: NonNegativeCents
    paid_by: ExpensePayers
    split: SplitId | SplitWeights

    def __post_init__(self) -> None:
        object.__setattr__(self, "paid_by", _checked_payers(self.paid_by, self.charge_cents))

    @property
    def contributions(self) -> Mapping[MemberId, NonNegativeCents]:
        """The amount each payer paid the merchant, in cents. For a sole payer this is the
        full current charge. The amounts add up to the expense total.
        """
        match self.paid_by:
            case Mapping() as amounts:
                return amounts
            case int() as payer:
                return frozendict({payer: self.charge_cents})
            case _:
                assert_never(self.paid_by)

    def resolve_split(self, definitions: Sequence[DefineSplit]) -> DefineSplit | SplitWeights:
        """Return the dated definition or one-off weights used by this expense.

        For a named split, choose its latest definition effective on or before that
        date. If none applies, RuleViolation identifies the expense, split, and date.
        A one-off split returns its stored weights.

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
        match self.split:
            case SplitWeights() as weights:
                return weights
            case str() as split_id:
                return _definition_for(definitions, split_id, self.date, expense_id=self.expense_id)
            case _:
                assert_never(self.split)


@dataclass(frozen=True)
class EditExpenseCharge:
    """Revise an existing expense's charge while preserving its ID, date, and split.

    Omit paid_by to keep the existing payer arrangement. A sole payer covers the
    new charge automatically. With several payers, the saved contributions must
    still add up to the charge. Supply a replacement payer or allocation when
    needed. The next snapshot recalculates shares and keeps recorded payments.

    If Jo paid $60 and Maya paid $20, raising the charge to $90 requires a new
    allocation. Recording $70 from Jo and $20 from Maya accounts for the full $90.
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
    """Allocate the expense charge in whole cents using the agreed weights.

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

    The shares add up to the expense charge. Payments between members
    leave this breakdown intact.
    """

    split: DefineSplit | SplitWeights
    """The dated definition in effect on the expense date, or the expense's one-off weights."""

    shares_cents: Mapping[MemberId, int]
    """Includes every participant, even one whose share rounds to zero."""

    def __post_init__(self) -> None:
        object.__setattr__(self, "shares_cents", frozendict(self.shares_cents))
