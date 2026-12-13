"""Load trusted research cases or an accepted story for the Codex skills."""

from collections.abc import Iterable, Iterator
from pathlib import Path
from runpy import run_path

from casebook import Scenario
from casebook.execution import run
from casebook.results import RunResult

from .candidates import ROOT, case_files


def _stories(path: Path) -> Iterator[Scenario]:
    """Use Casebook's case_* convention, excluding imported helpers and fixtures."""
    for name, case in run_path(str(path)).items():
        if name.startswith("case_") and isinstance(case, Scenario):
            yield case


def _run_files(paths: Iterable[Path]) -> list[RunResult]:
    """Check the whole selection for missing or duplicate stories before running it."""
    stories: dict[str, Scenario] = {}
    for path in paths:
        cases = list(_stories(path))
        if not cases:
            raise ValueError(f"{path} has no case_* scenarios.")
        for case in cases:
            if case.id in stories:
                raise ValueError(f"Duplicate candidate ID {case.id}")
            stories[case.id] = case
    return [run(story) for story in stories.values()]


def run_open() -> list[RunResult]:
    """Replay open findings and coverage together after an exploration."""
    return _run_files(case_files(open_only=True).values())


def run_source(source: str) -> list[RunResult]:
    """Replay an item, even if closed, or one unambiguous accepted scenario ID.

    Resolve identifiers only inside the checkout. Return the original Casebook
    results so the reviewer and viewer can inspect the same failed step.
    """
    if source.isdecimal():
        path = case_files().get(int(source))
        if path is None:
            raise ValueError(f"Unknown item {source}.")
        return _run_files([path])

    matches = [
        story
        for path in sorted((ROOT.parent / "scenarios").rglob("test_*.py"))
        for story in _stories(path)
        if story.id == source
    ]
    if len(matches) != 1:
        raise ValueError(f"Expected one accepted story named {source!r}, found {len(matches)}.")
    return [run(matches[0])]
