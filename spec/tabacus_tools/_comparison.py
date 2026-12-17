"""Compare recorded Casebook facts without loading stories or rendering the viewer."""

from collections.abc import Mapping, Sequence
from dataclasses import fields, is_dataclass

from casebook import Member
from casebook.results import AttemptResult, CheckResult, RunResult, Snapshot


def _step_label(value: object) -> str | None:
    match value:
        case AttemptResult() | CheckResult():
            location = value.location
        case _:
            return None
    origin = f"fixture {location.story_id}" if location.phase == "fixture" else "scenario"
    circle = f" in {location.group_key}" if location.group_key is not None else ""
    return f"{origin} step {location.number}{circle}"


def _story_difference(first: RunResult, second: RunResult) -> str | None:
    """Compare recorded facts, including names that Member equality ignores.

    A check or rejected attempt reuses a snapshot. Match those references
    within each execution and inspect the contents of each snapshot once.
    """
    left_states: dict[int, int] = {}
    right_states: dict[int, int] = {}

    def compare(left: object, right: object, path: str) -> str | None:
        if type(left) is not type(right):
            if label := _step_label(left):
                return f"{label} — step changed."
            return f"{path} changed."
        if isinstance(left, Snapshot):
            if id(left) in left_states or id(right) in right_states:
                if left_states.get(id(left)) != right_states.get(id(right)):
                    return f"{path} references a different snapshot."
                return None
            left_states[id(left)] = right_states[id(right)] = len(left_states)

        match left, right:
            case Mapping() as a, Mapping() as b:
                return compare_mappings(a, b, path)
            case tuple() as a, tuple() as b:
                return compare_sequences(a, b, path)
            case _ if is_dataclass(left) and not isinstance(left, type):
                if label := _step_label(left):
                    path = f"{label} — "
                elif path:
                    path += "."
                for field in fields(left):
                    a, b = getattr(left, field.name), getattr(right, field.name)
                    match left, field.name:
                        case CheckResult(), "checked":
                            # Use the same paths as the viewer for the three recorded values.
                            labels = ("step", "observation.expected", "observation.actual")
                            parts = zip(labels, a, b, strict=True)
                        case _:
                            parts = ((field.name, a, b),)
                    for name, first_value, second_value in parts:
                        if change := compare(first_value, second_value, path + name):
                            return change
            case _ if left != right:
                return f"{path} changed."
        return None

    def compare_mappings(
        left: Mapping[object, object], right: Mapping[object, object], path: str
    ) -> str | None:
        if left.keys() != right.keys():
            return f"{path} keys changed."
        if path == "initial" and tuple(left) != tuple(right):
            return f"{path} Circle order changed."
        # Member keys can include guests in rejected edits, outside the Circle.
        names = {key: key.name for key in right if isinstance(key, Member)}
        for key, value in left.items():
            match key:
                case Member(id=member_id, name=name):
                    entry = f"{path}[member {member_id}]"
                    if name != names[key]:
                        return f"{entry} name changed from {name!r} to {names[key]!r}."
                case None:
                    entry = path
                case _:
                    entry = f"{path}[{key!r}]"
            if change := compare(value, right[key], entry):
                return change
        return None

    def compare_sequences(
        left: tuple[object, ...], right: tuple[object, ...], path: str
    ) -> str | None:
        for index, (a, b) in enumerate(zip(left, right, strict=False), 1):
            if change := compare(a, b, f"{path}[{index}]"):
                return change
        if len(left) == len(right):
            return None
        longer, which = (left, "first") if len(left) > len(right) else (right, "second")
        extra = longer[min(len(left), len(right))]
        if label := _step_label(extra):
            return f"{label} appeared only on the {which} replay."
        return f"{path} count changed from {len(left)} to {len(right)}."

    return compare(first, second, "")


def first_difference(first: Sequence[RunResult], second: Sequence[RunResult]) -> str | None:
    """Explain the first difference between two ordered replays.

    Compare the supplied results without executing the stories again.
    A changed step is identified by its fixture or scenario location.
    Report a trailing story only if all earlier stories agree. Return None
    when the recorded facts agree.

    Casebook identifies members by ID. Reproducibility also checks names
    because a changed name can alter the story a reviewer sees.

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
