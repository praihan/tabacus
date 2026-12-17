"""Discover and replay trusted Casebook stories. Each file can be checked independently."""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import fields, is_dataclass
from itertools import zip_longest
from pathlib import Path
from runpy import run_path

from casebook import Scenario
from casebook.declaration.vocabulary import Member
from casebook.execution import run
from casebook.results import RunResult, Snapshot, StepResult

_SCENARIOS = Path(__file__).resolve().parents[1] / "scenarios"


def _scenarios_in(path: Path) -> list[Scenario]:
    """Collect case_* names in declaration order, including imported scenarios."""
    return [
        case
        for name, case in run_path(str(path)).items()
        if name.startswith("case_") and isinstance(case, Scenario)
    ]


def _unique(cases: Iterable[Scenario]) -> dict[str, Scenario]:
    selected = {}
    for case in cases:
        if not case.id.strip() or case.id in selected:
            raise ValueError(f"Empty or duplicate scenario ID {case.id!r}.")
        selected[case.id] = case
    return selected


def accepted() -> dict[str, Scenario]:
    """Build the trusted Casebook index once per caller. Rebuild it after edits."""
    return _unique(
        case for path in sorted(_SCENARIOS.rglob("test_*.py")) for case in _scenarios_in(path)
    )


def run_scenarios(*story_ids: str) -> list[RunResult]:
    """Validate the full selection first, then replay accepted stories in request order."""
    keys = set(story_ids)
    if not keys or len(keys) != len(story_ids):
        raise ValueError("Supply one or more distinct scenario IDs.")
    stories = accepted()
    if missing := keys - stories.keys():
        raise ValueError(f"Unknown accepted scenario IDs: {sorted(missing)}.")
    return [run(stories[key]) for key in story_ids]


def run_file(path: Path) -> list[RunResult]:
    """Load one declaration file afresh and replay its unique cases in source order."""
    cases = _unique(_scenarios_in(path))
    if not cases:
        raise ValueError(f"{path} has no case_* scenarios.")
    return [run(case) for case in cases.values()]


def _step_label(step: StepResult) -> str:
    location = step.location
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
            return f"{path} changed."
        if isinstance(left, Snapshot):
            if id(left) in left_states or id(right) in right_states:
                if left_states.get(id(left)) != right_states.get(id(right)):
                    return f"{path} references a different snapshot."
                return None
            left_states[id(left)] = right_states[id(right)] = len(left_states)

        if is_dataclass(left) and not isinstance(left, type):
            if isinstance(left, StepResult):
                path = f"{_step_label(left)} — "
            elif path:
                path += "."
            for field in fields(left):
                a, b = getattr(left, field.name), getattr(right, field.name)
                if change := compare(a, b, path + field.name):
                    return change
        elif isinstance(left, Mapping) and isinstance(right, Mapping):
            if left.keys() != right.keys():
                return f"{path} keys changed."
            if path in ("initial", "final") and tuple(left) != tuple(right):
                return f"{path} Circle order changed."
            # Member keys can include guests in rejected edits, outside the Circle.
            names = {key: key.name for key in right if isinstance(key, Member)}
            for key, value in left.items():
                entry = path if key is None else f"{path}[{key!r}]"
                if isinstance(key, Member):
                    entry = f"{path}[member {key.id}]"
                    if key.name != names[key]:
                        return f"{entry} name changed from {key.name!r} to {names[key]!r}."
                if change := compare(value, right[key], entry):
                    return change
        elif isinstance(left, tuple) and isinstance(right, tuple):
            for index, (a, b) in enumerate(zip(left, right, strict=False), 1):
                if change := compare(a, b, f"{path}[{index}]"):
                    return change
            if len(left) != len(right):
                if path == "steps":
                    extra = (left if len(left) > len(right) else right)[min(len(left), len(right))]
                    which = "first" if len(left) > len(right) else "second"
                    return f"{_step_label(extra)} appeared only on the {which} replay."
                return f"{path} count changed from {len(left)} to {len(right)}."
        elif left != right:
            return f"{path} changed."
        return None

    return compare(first, second, "")


def first_difference(first: Sequence[RunResult], second: Sequence[RunResult]) -> str | None:
    """Explain the first change in replay order, or return None for a stable replay."""
    for position, (a, b) in enumerate(zip_longest(first, second), 1):
        if a is None:
            assert b is not None
            return f"{b.story_id} appeared only on the second replay."
        if b is None:
            return f"{a.story_id} was missing on the second replay."
        if a.story_id != b.story_id:
            return f"Story {position} changed from {a.story_id} to {b.story_id}."
        if change := _story_difference(a, b):
            return f"{a.story_id} · {change}"
    return None
