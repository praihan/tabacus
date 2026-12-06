"""A named split describes how Circle members share a cost.

- Each dated definition identifies the participants, their relative
  shares, and the day those terms take effect.
- A bill refers to the named split. Its date determines which definition
  supplies the shares.
"""

from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass
from typing import Self, final

from ._amounts import _validated_int
from ._dates import CalendarDate
from ._errors import RuleViolation
from ._ids import DefinitionId, ExpenseId, MemberId, SplitId


@final
class ShareWeight(int):
    """A weight is the number of shares one participant holds in a split.

    - Each participant has at least one whole share.
    - A member omitted from the split has no share of its bills.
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
    """The relative shares of the members who participate in a split.

    - At least one member participates.
    - Each participant has a positive whole number of shares.
    - Later changes to the input mapping leave these weights intact.
    """

    _weights: frozendict[MemberId, ShareWeight]

    def __init__(self, shares: Mapping[MemberId, ShareWeight]) -> None:
        weights = frozendict(shares)
        if not weights:
            raise RuleViolation("A named split needs at least one participant.")
        object.__setattr__(self, "_weights", weights)

    def __getitem__(self, member: MemberId) -> ShareWeight:
        return self._weights[member]

    def __iter__(self) -> Iterator[MemberId]:
        return iter(self._weights)

    def __len__(self) -> int:
        return len(self._weights)

    def __hash__(self) -> int:
        return hash(self._weights)


@dataclass(frozen=True)
class DefineSplit:
    """A split definition sets the terms of a named split from a particular date.

    - Each participant belongs to the Circle and has a positive whole
      number of shares. At least one member participates. Before rounding,
      two shares cover twice as much of the bill as one share.
    - All definitions for the agreement share its split ID. Each definition
      has its own ID. At most one starts on any given date for that split.
    - The terms apply from the beginning of their start date until the next
      definition takes effect, including to bills already entered for that
      period.

    Ana and Ben share studio costs two shares to one in May, then equally
    from June 1. Ben's share of a $90 visit is $30 on May 31 and $45 on
    June 1, even if they enter the June bill first.
    """

    split_id: SplitId
    definition_id: DefinitionId
    effective_on: CalendarDate
    shares: SplitWeights


@dataclass(frozen=True)
class EditSplitDefinition:
    """A split edit changes the participants and shares of one dated definition.

    - The edit names the definition by ID and gives the full set of members
      who share the cost. Anyone left out has no share under these terms.
    - The definition keeps its ID, named split, and start date. Each bill
      covered by that definition uses the edited shares.
    - Payments already made still count at their recorded amounts.

    Ana paid $90 for a May visit, and Ben paid her his $30 share. They later
    agree that Ben will cover two thirds of May's costs. Editing the May
    definition makes his share $60. His $30 payment leaves $30 due.
    """

    definition_id: DefinitionId
    shares: SplitWeights


def _definition_for(
    definitions: Sequence[DefineSplit],
    split_id: SplitId,
    bill_date: CalendarDate,
    *,
    expense_id: ExpenseId,
) -> DefineSplit:
    """Find the definition of the chosen split that applies on the bill date.

    - The applicable definition has the latest start date on or before
      the bill date. A definition applies on its own start date.
    - If the split has no definition by that date, the lookup raises
      `RuleViolation` identifying the bill, split, and bill date.
    """
    eligible = (d for d in definitions if d.split_id == split_id and d.effective_on <= bill_date)
    definition = max(eligible, key=lambda d: d.effective_on, default=None)
    if definition is None:
        raise RuleViolation(
            f"Bill {expense_id!r} uses split {split_id!r}, which has no definition "
            f"on or before {bill_date.value.isoformat()}."
        )
    return definition
