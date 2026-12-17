"""Execute trusted Casebook stories and compare recorded outcomes.

Accepted scenarios have unique IDs across the specification. A research
file needs unique IDs only within that file.

Comparisons use the recorded Casebook facts directly, so verification
can run independently of research storage and the viewer.
"""

from collections.abc import Iterable
from pathlib import Path
from runpy import run_path

from casebook import Scenario
from casebook.execution import run
from casebook.results import RunResult

from ._comparison import first_difference

__all__ = ["accepted", "first_difference", "run_file", "run_scenarios"]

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
