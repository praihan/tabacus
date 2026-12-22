"""Compare two executions of the same Casebook stories in recording order.

Ordinary Python equality can hide differences in the evidence.

    First execution       Second execution       Difference
    Ana (ID 1)            Ann (ID 1)             Member name
    {Ana: 2, Bo: 2}       {Bo: 2, Ana: 2}        Key order
    Shared snapshot       Equal snapshot copy    Reference reuse

Check member names as well as IDs. Preserve the recorded order of
mappings and sequences, even in the expected values of passing checks.

Each execution creates its own snapshots. Both must reuse them at the
same points within a story.

    Step                  First    Second
    Founding                A        X
    Expense                 B        Y
    Check                   B        Y
    Rejected correction     B        Y

Number snapshots locally on first encounter. When a snapshot recurs,
compare its number with the corresponding number in the other execution.
This detects a copied snapshot even when all its fields agree and avoids
comparing shared contents repeatedly.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import fields, is_dataclass
from typing import TYPE_CHECKING

from casebook import Member
from casebook.results import AttemptResult, CheckResult, RunResult, Snapshot

if TYPE_CHECKING:
    from _typeshed import DataclassInstance


def _step_label(value: object) -> str | None:
    if not isinstance(value, AttemptResult | CheckResult):
        return None
    location = value.location
    origin = f"fixture {location.story_id}" if location.phase == "fixture" else "scenario"
    circle = f" in {location.group_key}" if location.group_key is not None else ""
    return f"{origin} step {location.number}{circle}"


def _evidence_fields(record: DataclassInstance) -> Iterable[str]:
    """Compare an attempt's public snapshots independently of how Casebook stores them."""
    if isinstance(record, AttemptResult):
        return (
            "location",
            "step",
            "observation",
            "before",
            "after",
            "committed",
            "focus_member",
            "commentary",
        )
    return (field.name for field in fields(record))


def _story_difference(first: RunResult, second: RunResult) -> str | None:
    """Compare one story, numbering snapshots independently in each execution."""
    left_states: dict[int, int] = {}
    right_states: dict[int, int] = {}

    def compare(left: object, right: object, path: str) -> str | None:
        if type(left) is not type(right):
            if label := _step_label(left):
                return f"{label} — step changed."
            return f"{path} changed."

        if isinstance(left, Snapshot):
            left_number = left_states.get(id(left))
            right_number = right_states.get(id(right))
            if left_number != right_number:
                return f"{path} references a different snapshot."
            if left_number is not None:
                return None

            # Both snapshots are new. Give them the same local number.
            number = len(left_states)
            left_states[id(left)] = number
            right_states[id(right)] = number

        match left, right:
            case Mapping() as a, Mapping() as b:
                return compare_mappings(a, b, path)
            case tuple() as a, tuple() as b:
                return compare_sequences(a, b, path)
            case _ if is_dataclass(left) and not isinstance(left, type):
                return compare_records(left, right, path)
            case _ if left != right:
                return f"{path} changed."
        return None

    def compare_records(left: DataclassInstance, right: object, path: str) -> str | None:
        """Compare recorded evidence and identify steps by their Casebook location."""
        if label := _step_label(left):
            path = f"{label} — "
        elif path:
            path += "."

        for name in _evidence_fields(left):
            a, b = getattr(left, name), getattr(right, name)
            if isinstance(left, CheckResult) and name == "checked":
                # Name the parts of the check so a diagnostic explains which value changed.
                labels = ("step", "observation.expected", "observation.actual")
                for label, left_part, right_part in zip(labels, a, b, strict=True):
                    if change := compare(left_part, right_part, path + label):
                        return change
            elif change := compare(a, b, path + name):
                return change
        return None

    def compare_mappings(
        left: Mapping[object, object], right: Mapping[object, object], path: str
    ) -> str | None:
        """Check names even for nonmembers in rejected edits. Member equality uses IDs."""
        if left.keys() != right.keys():
            return f"{path} keys changed."
        if tuple(left) != tuple(right):
            if path == "initial":
                return "initial Circle order changed."
            return f"{path} key order changed."

        for (key, a), (other, b) in zip(left.items(), right.items(), strict=True):
            match key, other:
                case Member(id=member_id, name=name), Member(name=other_name):
                    entry = f"{path}[member {member_id}]"
                    if name != other_name:
                        return f"{entry} name changed from {name!r} to {other_name!r}."
                case None, None:
                    entry = path
                case _:
                    entry = f"{path}[{key!r}]"
            if change := compare(a, b, entry):
                return change
        return None

    def compare_sequences(
        left: tuple[object, ...], right: tuple[object, ...], path: str
    ) -> str | None:
        """Report a difference in the shared prefix before a missing or extra step."""
        for index, (a, b) in enumerate(zip(left, right, strict=False), 1):
            if change := compare(a, b, f"{path}[{index}]"):
                return change
        if len(left) == len(right):
            return None

        if len(left) > len(right):
            extra, replay = left[len(right)], "first"
        else:
            extra, replay = right[len(left)], "second"
        if label := _step_label(extra):
            return f"{label} appeared only on the {replay} replay."
        return f"{path} count changed from {len(left)} to {len(right)}."

    return compare(first, second, "")


def first_difference(first: Sequence[RunResult], second: Sequence[RunResult]) -> str | None:
    """Describe the first difference between ordered replays, or return None.

    Identify changed steps by their fixture or scenario location.
    Report a trailing story only when all earlier stories agree.

    >>> from dataclasses import replace
    >>> from tabacus_tools.replay import run_scenarios
    >>> runs = run_scenarios("payments.partial_rent")
    >>> revised = replace(runs[0], title="A different title")
    >>> first_difference(runs, [revised])
    'payments.partial_rent · title changed.'
    """
    for position, (a, b) in enumerate(zip(first, second, strict=False), 1):
        if a.story_id != b.story_id:
            return f"Story {position} changed from {a.story_id} to {b.story_id}."
        if change := _story_difference(a, b):
            return f"{a.story_id} · {change}"
    if len(first) < len(second):
        return f"{second[len(first)].story_id} appeared only on the second replay."
    if len(first) > len(second):
        return f"{first[len(second)].story_id} was missing on the second replay."
    return None
