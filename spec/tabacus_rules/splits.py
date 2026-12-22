"""One-off splits assign weights or exact amounts to a single expense.

Named splits reuse relative weights across expenses. Each dated definition
sets a complete set of participants and weights. An expense's date selects
which definition applies, including when someone enters the expense later.

Related design

- [Named and one-off agreements](../design/splits.md#agreements)
- [Participants and weights](../design/splits.md#methods)
- [Effective dates](../design/splits.md#dates)
- [Changing a named split](../design/splits.md#changes)
"""

from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Self, final

from ._amounts import NonNegativeCents, _validated_int
from ._errors import RuleViolation
from .dates import CalendarDate
from .ids import DefinitionId, ExpenseId, MemberId, SplitId


@final
class ShareWeight(int):
    """A participant's positive whole-number weight in a proportional split.

    Weight 2 gives twice the unrounded share of weight 1. A participant's
    share can round to zero. Omit a member to exclude them from the split.
    Construct a weight from a plain integer of at least one or an existing
    ShareWeight. Other inputs raise RuleViolation.
    """

    def __new__(cls, value: int) -> Self:
        return _validated_int(
            cls,
            value,
            minimum=1,
            error="A share weight must be a positive whole number.",
        )


@final
@dataclass(frozen=True, slots=True, eq=False)
class SplitWeights(Mapping[MemberId, ShareWeight]):
    """An immutable mapping from participating members to their ShareWeight values.

    Supply at least one member. The mapping is copied when created. Its equality
    and hash depend on the member IDs and weights regardless of insertion order.
    Looking up an omitted member raises KeyError.

    >>> from tabacus_rules import MemberId, ShareWeight, SplitWeights
    >>> jo = MemberId(1)
    >>> agreed = {jo: ShareWeight(2)}
    >>> weights = SplitWeights(weights=agreed)
    >>> agreed.clear()
    >>> weights[jo]
    2
    """

    _weights: frozendict[MemberId, ShareWeight]

    def __init__(self, weights: Mapping[MemberId, ShareWeight]) -> None:
        by_member = frozendict(weights)
        if not by_member:
            raise RuleViolation("A split needs at least one participant.")
        object.__setattr__(self, "_weights", by_member)

    def __getitem__(self, member: MemberId) -> ShareWeight:
        return self._weights[member]

    def __iter__(self) -> Iterator[MemberId]:
        return iter(self._weights)

    def __len__(self) -> int:
        return len(self._weights)

    def __hash__(self) -> int:
        return hash(self._weights)

    def has_same_proportions(self, other: SplitWeights) -> bool:
        """Compare each participant's exact fraction of the total, so 1:3 and 2:6 agree."""
        if self.keys() != other.keys():
            return False
        total = sum(self.values())
        other_total = sum(other.values())
        return all(weight * other_total == other[member] * total for member, weight in self.items())


@final
@dataclass(frozen=True, slots=True)
class ExactShares:
    """Fixed shares for one expense, in whole cents.

    Copy the amounts so later edits cannot change the agreement. A member
    assigned zero remains a participant. The expense checks the total.
    """

    amounts: frozendict[MemberId, NonNegativeCents]

    def __init__(self, amounts: Mapping[MemberId, NonNegativeCents]) -> None:
        if not amounts:
            raise RuleViolation("A split needs at least one participant.")
        shares = frozendict((member, NonNegativeCents(cents)) for member, cents in amounts.items())
        object.__setattr__(self, "amounts", shares)


@dataclass(frozen=True)
class DefineSplit:
    """Set a named split's terms from the beginning of effective_on.

    split_id identifies the agreement. definition_id identifies this set of terms
    and is unique among definitions in the Circle. A split has at most one
    definition per start date. The terms apply through the day before the next
    definition starts, including to expenses already entered for that period.
    """

    split_id: SplitId
    definition_id: DefinitionId
    effective_on: CalendarDate
    weights: SplitWeights


@dataclass(frozen=True)
class EditSplitDefinition:
    """Replace the participants and weights of a definition belonging to the named split.

    The definition keeps its ID, split ID, and effective date. Expenses using it
    recalculate their shares under the replacement terms. Other definitions,
    one-off splits, and recorded payment amounts keep their values.

    If Jo's share of an expense rises from $30 to $60 after she paid $30, that
    payment still counts. The correction leaves another $30 due on those entries.
    """

    split_id: SplitId
    definition_id: DefinitionId
    weights: SplitWeights


def _definition_for(
    definitions: Sequence[DefineSplit],
    split_id: SplitId,
    bill_date: CalendarDate,
    *,
    expense_id: ExpenseId,
) -> DefineSplit:
    """Find the chosen split's latest definition effective on or before the expense
    date. If none applies, raise RuleViolation identifying the expense, split,
    and date.
    """
    eligible = (d for d in definitions if d.split_id == split_id and d.effective_on <= bill_date)
    definition = max(eligible, key=lambda d: d.effective_on, default=None)
    if definition is None:
        raise RuleViolation(
            f"Expense {expense_id!r} uses split {split_id!r}, which has no definition "
            f"on or before {bill_date.value.isoformat()}."
        )
    return definition
