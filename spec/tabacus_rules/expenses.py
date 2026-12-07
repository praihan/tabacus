"""An expense records the merchant charge, payer contributions, and split agreement.

Contributions say who covered the charge. Shares say who bears the cost.
A Circle member can pay for an expense without taking a share of it.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field, replace

from ._amounts import NonNegativeCents
from ._dates import CalendarDate
from ._errors import RuleViolation
from ._ids import DefinitionId, ExpenseId, MemberId, SplitId
from .splits import DefineSplit, SplitWeights, _definition_for

type ExpensePayers = MemberId | Mapping[MemberId, NonNegativeCents]
"""One member who covers the full charge, or a mapping from payers to the exact cents each
contributed.
"""


def _checked_payers(payers: ExpensePayers, charge: NonNegativeCents) -> ExpensePayers:
    if isinstance(payers, int):
        return payers
    amounts = frozendict((person, NonNegativeCents(cents)) for person, cents in payers.items())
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

    Choose one named split or one set of one-off weights. A named split uses the
    definition effective on the expense date. One-off weights stay with the expense.

    A sole payer covers the full charge. Exact contributions from several payers
    must add up to the charge. A charge of zero is valid. Each payer gets credit
    for their contribution even if they have no share.
    """

    expense_id: ExpenseId
    date: CalendarDate
    charge_cents: NonNegativeCents
    paid_by: ExpensePayers
    split_id: SplitId | None = None
    one_off_shares: SplitWeights | None = field(default=None, kw_only=True)

    def __post_init__(self) -> None:
        if (self.split_id is None) == (self.one_off_shares is None):
            raise RuleViolation(
                "Choose one named split or one set of one-off shares for the expense."
            )
        object.__setattr__(self, "paid_by", _checked_payers(self.paid_by, self.charge_cents))

    @property
    def contributions(self) -> Mapping[MemberId, NonNegativeCents]:
        """The amount each payer paid the merchant, in cents. For a sole payer this is the
        full current charge. The amounts add up to the expense total.
        """
        if isinstance(self.paid_by, Mapping):
            return self.paid_by
        return frozendict({self.paid_by: self.charge_cents})

    def split_terms(
        self, definitions: Sequence[DefineSplit]
    ) -> tuple[DefinitionId | None, SplitWeights]:
        """Return the definition ID and weights that apply on the expense date.

        For a named split, choose its latest definition effective on or before that
        date. If none applies, RuleViolation identifies the expense, split, and date.
        A one-off split returns None for the definition ID and its stored weights.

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
        >>> expense.split_terms((next_terms, first)) == (next_terms.definition_id, equal)
        True
        """
        if self.one_off_shares is not None:
            return None, self.one_off_shares
        assert self.split_id is not None
        definition = _definition_for(
            definitions, self.split_id, self.date, expense_id=self.expense_id
        )
        return definition.definition_id, definition.shares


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
    """One expense's shares as calculated by explore for this snapshot.

    definition_id identifies the dated definition used, or is None for a one-off
    split. shares_cents includes every participant, even one whose share rounds
    to zero. Shares add up to the charge. Payments between members leave this
    breakdown intact.
    """

    definition_id: DefinitionId | None
    shares_cents: Mapping[MemberId, int]

    def __post_init__(self) -> None:
        object.__setattr__(self, "shares_cents", frozendict(self.shares_cents))
