"""Run trusted declarations from the research queues or the accepted Casebook.

Discovery executes Python files to collect declarations. The catalog checks
the full selection before running any scenario. A failed expectation returns
a RunResult with the failed step intact.
"""

from collections.abc import Iterable
from pathlib import Path
from runpy import run_path

from casebook import Scenario
from casebook.execution import run
from casebook.results import RunResult

from . import research

_SCENARIOS = Path(__file__).resolve().parents[1] / "scenarios"


def _scenarios_in(path: Path) -> list[Scenario]:
    """Collect case_* names in module order, including imported scenarios."""
    return [
        case
        for name, case in run_path(str(path)).items()
        if name.startswith("case_") and isinstance(case, Scenario)
    ]


def _candidate_scenarios(paths: Iterable[Path]) -> list[Scenario]:
    """Require a scenario in every file and a unique ID for each selected scenario."""
    selected: dict[str, Scenario] = {}
    for path in paths:
        cases = _scenarios_in(path)
        if not cases:
            raise ValueError(f"{path} has no case_* scenarios.")
        for case in cases:
            if case.id in selected:
                raise ValueError(f"Duplicate candidate ID {case.id}")
            selected[case.id] = case
    return list(selected.values())


def _accepted_scenarios(story_ids: tuple[str, ...]) -> list[Scenario]:
    """Scan the accepted catalog once, checking uniqueness only for requested IDs."""
    requested = set(story_ids)
    if not requested or len(requested) != len(story_ids):
        raise ValueError("Supply one or more distinct scenario IDs.")

    selected: dict[str, Scenario] = {}
    for path in sorted(_SCENARIOS.rglob("test_*.py")):
        for case in _scenarios_in(path):
            if case.id not in requested:
                continue
            if case.id in selected:
                raise ValueError(f"Duplicate accepted scenario ID {case.id!r}.")
            selected[case.id] = case

    if missing := requested.difference(selected):
        raise ValueError(f"Unknown accepted scenario IDs: {sorted(missing)}.")
    return [selected[key] for key in story_ids]


def run_finding(number: int) -> list[RunResult]:
    """Run a numbered finding or coverage item in declaration order.

    Both queues share one numbering scheme. Closed items remain available
    for replay. An unknown number raises ValueError. A failed expectation
    returns a result with the failed step as its last step.
    """
    if type(number) is not int or number < 1:
        raise ValueError("Supply a positive item number.")
    path = research.case_files().get(number)
    if path is None:
        raise ValueError(f"Unknown item {number:03d}.")
    return [run(case) for case in _candidate_scenarios([path])]


def run_open() -> list[RunResult]:
    """Run open items in number order, preserving declaration order within each item."""
    paths = research.case_files(open_only=True).values()
    return [run(case) for case in _candidate_scenarios(paths)]


def run_scenarios(*story_ids: str) -> list[RunResult]:
    """Run accepted scenarios in the requested order.

    Supply one or more distinct story IDs. An unknown, repeated or ambiguous
    ID raises ValueError before any scenario runs.
    """
    return [run(case) for case in _accepted_scenarios(story_ids)]
