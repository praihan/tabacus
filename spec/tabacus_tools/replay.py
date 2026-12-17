"""Execute trusted Casebook stories and compare recorded outcomes.

Accepted scenarios have unique IDs across the specification. A research
file needs unique IDs only within that file.

Comparisons use the recorded Casebook facts directly, so verification
can run independently of research storage and the viewer.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import fields, is_dataclass
from pathlib import Path
from runpy import run_path

from casebook import Scenario
from casebook.declaration.vocabulary import Member
from casebook.execution import run
from casebook.results import AttemptResult, CheckResult, RunResult, Snapshot, StepResult

_SCENARIOS = Path(__file__).resolve().parents[1] / "scenarios"
# isinstance needs the concrete classes behind the StepResult type alias.
_STEP_TYPES = (AttemptResult, CheckResult)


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
    """Load accepted scenario declarations and index them by story ID.

    Each call executes the declaration files afresh. The scenarios
    themselves run only when requested. Empty or duplicate IDs raise
    ValueError.
    """
    return _unique(
        case for path in sorted(_SCENARIOS.rglob("test_*.py")) for case in _scenarios_in(path)
    )


def run_scenarios(*story_ids: str) -> list[RunResult]:
    """Execute accepted scenarios in the requested order.

    Validate the whole selection before running any story. An empty
    selection, an unknown ID or a repeated ID raises ValueError.

    >>> runs = run_scenarios("payments.rent_overpayment", "payments.partial_rent")
    >>> [run.story_id for run in runs]
    ['payments.rent_overpayment', 'payments.partial_rent']
    """
    keys = set(story_ids)
    if not keys or len(keys) != len(story_ids):
        raise ValueError("Supply one or more distinct scenario IDs.")
    stories = accepted()
    if missing := keys - stories.keys():
        raise ValueError(f"Unknown accepted scenario IDs: {sorted(missing)}.")
    return [run(stories[key]) for key in story_ids]


def run_file(path: Path) -> list[RunResult]:
    """Run the case_* scenarios in one trusted Python file in declaration order.

    Each call executes the file afresh, including any top-level Python.
    Check that the file exposes at least one scenario and that its IDs
    are distinct and nonempty before running the stories.
    """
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
            if isinstance(left, _STEP_TYPES):
                return f"{_step_label(left)} — step changed."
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
                if isinstance(left, _STEP_TYPES):
                    path = f"{_step_label(left)} — "
                elif path:
                    path += "."
                for field in fields(left):
                    a, b = getattr(left, field.name), getattr(right, field.name)
                    if isinstance(left, CheckResult) and field.name == "checked":
                        # Use the same paths as the viewer for the three recorded values.
                        labels = ("step", "observation.expected", "observation.actual")
                        parts = zip(labels, a, b, strict=True)
                    else:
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
            entry = path if key is None else f"{path}[{key!r}]"
            if isinstance(key, Member):
                entry = f"{path}[member {key.id}]"
                if key.name != names[key]:
                    return f"{entry} name changed from {key.name!r} to {names[key]!r}."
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
        if isinstance(extra, _STEP_TYPES):
            return f"{_step_label(extra)} appeared only on the {which} replay."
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
