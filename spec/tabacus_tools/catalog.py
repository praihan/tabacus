"""Discover trusted Casebook declarations and verify candidate evidence."""

from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path
from runpy import run_path

from casebook import Scenario
from casebook.declaration.expectations import Rejects
from casebook.execution import run
from casebook.reporting import render_failure
from casebook.results import Comparison, RunResult

from . import evidence, research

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


def _candidates(findings: Iterable[research.Finding]) -> dict[int, list[Scenario]]:
    by_number = {}
    for item in findings:
        cases = _scenarios_in(item.cases)
        if not cases:
            raise ValueError(f"{item.cases} has no case_* scenarios.")
        by_number[item.number] = cases
    _unique(case for cases in by_number.values() for case in cases)
    return by_number


def run_finding(number: int | research.Finding) -> list[RunResult]:
    """Replay a number or a previously read finding in declaration order."""
    item = number if isinstance(number, research.Finding) else research.read_index().finding(number)
    return [run(case) for case in _candidates([item])[item.number]]


def run_open() -> list[RunResult]:
    """Replay every open item in number order, including routine findings."""
    items = research.read_index().findings.values()
    candidates = _candidates(items)
    return [run(case) for cases in candidates.values() for case in cases]


@dataclass(frozen=True)
class Issue:
    """Keep failures distinct from unstable traces and malformed evidence."""

    number: int
    kind: str
    message: str


@dataclass(frozen=True)
class Verification:
    """One snapshot of checked records and their original replays."""

    index: research.Index
    runs: dict[int, list[RunResult]]
    repeated: tuple[int, ...]
    issues: list[Issue]


def _check(item: research.Finding, runs: list[RunResult]) -> Iterable[Issue]:
    for result in runs:
        if not result.passed:
            yield Issue(item.number, "failure", render_failure(result))
        elif not any(
            isinstance(s.observation, Comparison) or isinstance(s.step, Rejects)
            for s in result.steps
        ):
            yield Issue(
                item.number, "authoring", f"{result.story_id} has no assertion or rejection."
            )
    try:
        evidence.select(item, runs)
    except ValueError as error:
        yield Issue(item.number, "authoring", f"{item.cases.name}: {error}")


def verify(changed: Iterable[int] = (), *, include_open: bool = True) -> Verification:
    """Check changed findings twice, plus other open items once by default.

    Validate the selection and declarations before execution. A bad assertion is
    evidence. Preserve its full trace even if later points become unreachable.
    """
    index = research.read_index()
    repeat = {index.finding(n).number for n in changed}
    selected = [f for n, f in index.findings.items() if include_open or n in repeat]
    return _verify(index, _candidates(selected), repeat)


def verify_draft(item: research.Finding, index: research.Index) -> Verification:
    """Check IDs across the prospective inbox, then replay only this draft twice."""
    items = index.findings | {item.number: item}
    cases = _candidates(items.values())[item.number]
    preview = research.Index(items, max(index.next_number, item.number + 1))
    return _verify(preview, {item.number: cases}, {item.number})


def _verify(
    index: research.Index, first: dict[int, list[Scenario]], repeat: set[int]
) -> Verification:
    runs = {}
    issues = []
    for n, cases in first.items():
        item = index.finding(n)
        runs[n] = []
        try:
            for case in cases:
                runs[n].append(run(case))
            issues.extend(_check(item, runs[n]))
            if n in repeat:
                second = [run(case) for case in _candidates([item])[n]]
                # Member equality intentionally ignores display names. Capture checks those too.
                if second != runs[n] or any(
                    evidence.capture(a) != evidence.capture(b)
                    for a, b in zip(runs[n], second, strict=True)
                ):
                    issues.append(Issue(n, "unstable", "The two replays differ."))
                    issues.extend(
                        Issue(n, "failure", render_failure(r)) for r in second if not r.passed
                    )
        except Exception as error:  # noqa: BLE001 - isolate a broken story, keep checking the rest
            issues.append(
                Issue(n, "authoring", f"{item.cases.parent.name}: {type(error).__name__}: {error}")
            )
    return Verification(index, runs, tuple(sorted(repeat)), issues)
