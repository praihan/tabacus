"""Read, verify and review research findings.

    finding.md ──► Finding
                      │ verify()
    cases.py ─────────┤
                      ▼
                 Verification
                      │ for_review()
                      ▼
                 ReviewSelection ──► Viewer

Reading a finding loads only the written record. Verification executes
the Python in cases.py, so only verify trusted files. It compares two
fresh executions and keeps the first set of results for review.

A reproducible failed expectation can be the discovery worth reviewing.
An invalid story or an inconsistent replay makes the evidence unreliable.

    Issue        Meaning                         Blocks review?
    failure      Unmet expectation                     No
    authoring    Invalid record or story               Yes
    unstable     Executions differed                   Yes

Any blocker prevents completion and review. Otherwise, failed stories
take priority over the author's chosen example and optional control.

Use brief() to survey completed findings and finding(name) to read one.
See _storage.py for the directory layout and WIP convention.
"""

from collections.abc import Iterator
from dataclasses import dataclass, replace
from pathlib import Path
from traceback import format_exception_only
from typing import Literal, cast, get_args

from casebook.results import AttemptResult, CheckResult, Rejected, RunResult
lazy from casebook.reporting import render_failure

from . import _storage
lazy from . import replay

ROOT = Path(__file__).resolve().parents[1] / "exploration"

type FindingKind = Literal["surprise", "ambiguity", "contradiction", "coverage"]
"""Category of a research finding, as recorded in the TOML header."""


def _has_evidence(run: RunResult) -> bool:
    """A successful edit alone leaves its effect untested."""
    for step in run.steps:
        match step:
            case CheckResult() | AttemptResult(observation=Rejected()):
                return True
    return False


@dataclass(frozen=True)
class Finding:
    """The written record at the time of reading. Reread finding.md after edits."""

    path: Path
    """Path to finding.md when read. After a folder rename, use the updated record."""

    title: str
    summary: str
    """Opening paragraph used in the review brief, with wrapped lines joined."""

    kind: FindingKind

    example: str
    """Local ID of the story that demonstrates the consequence."""

    control: str | None = None
    """Local ID of a second story that clarifies the comparison, if present."""

    @property
    def name(self) -> str:
        """Return the folder name without WIP-. Changing the title preserves the name."""
        return self.path.parent.name.removeprefix(_storage.WIP)

    @property
    def cases(self) -> Path:
        """Return the path to the adjacent cases.py without executing it."""
        return self.path.with_name("cases.py")

    def _run_cases(self) -> tuple[RunResult, ...] | Issue:
        """Isolate story errors here so errors in verification itself propagate."""
        try:
            runs = replay.run_file(self.cases)
        except Exception as error:  # noqa: BLE001 - isolate errors in authored stories
            detail = "".join(format_exception_only(error)).rstrip()
            return Issue(self.name, "authoring", f"{self.path.parent.name}/cases.py: {detail}")
        return tuple(runs)

    def _check_evidence(self, runs: tuple[RunResult, ...]) -> Iterator[Issue]:
        for run in runs:
            if not run.passed:
                yield Issue(self.name, "failure", render_failure(run))
            elif not _has_evidence(run):
                yield Issue(
                    self.name, "authoring", f"{run.story_id} has no assertion or rejection."
                )

    def _check_replay(self, first: tuple[RunResult, ...], issues: list[Issue]) -> None:
        """Report the first replay difference and any failures unique to the second run."""
        second = self._run_cases()
        if isinstance(second, Issue):
            issues.append(second)
            return

        difference = replay.first_difference(first, second)
        if difference is None:
            return

        issues.append(Issue(self.name, "unstable", difference))
        for run in second:
            if run.passed:
                continue

            failure = Issue(self.name, "failure", render_failure(run))
            if failure not in issues:
                issues.append(failure)

    @property
    def _review_ids(self) -> tuple[str, ...]:
        return (self.example,) if self.control is None else (self.example, self.control)

    def _check_references(self, runs: tuple[RunResult, ...]) -> Iterator[Issue]:
        """Validate both review references even when another story failed."""
        by_id = {run.story_id: run for run in runs}
        for story_id in self._review_ids:
            run = by_id.get(story_id)
            if run is None:
                yield Issue(self.name, "authoring", f"Unknown case {story_id!r} for {self.name}.")
            elif run.passed and run.focus is None:
                yield Issue(
                    self.name, "authoring", f"{story_id} needs a focus for finding {self.name}."
                )

    def verify(self) -> Verification:
        """Run the current cases.py and check whether its evidence is reviewable.

        Passing stories need an assertion or expected rejection. A passing
        example or control also needs a focus. If the first run cannot
        finish, stop there. Otherwise preserve it for inspection even if
        the second run fails. Verification leaves the folder in place.
        """
        first = self._run_cases()
        if isinstance(first, Issue):
            return Verification(self, (), (first,))

        issues = list(self._check_evidence(first))
        self._check_replay(first, issues)
        issues.extend(self._check_references(first))

        return Verification(self, first, tuple(issues))


@dataclass(frozen=True)
class Issue:
    """One problem found while reading or verifying a finding."""

    name: str
    """The finding name, or the offending folder name if discovery failed."""

    kind: Literal["failure", "authoring", "unstable"]
    """A failure records an unmet expectation. An authoring issue identifies
    a problem with the record or stories. An unstable replay means the two
    executions differed.
    """

    message: str

    @property
    def blocks_review(self) -> bool:
        """An unmet expectation can be reviewed if the story replays consistently."""
        return self.kind != "failure"


@dataclass(frozen=True)
class ReviewCases:
    """The passing example and optional control selected by the finding's story IDs."""

    example: RunResult
    control: RunResult | None = None

    @property
    def runs(self) -> tuple[RunResult] | tuple[RunResult, RunResult]:
        """Return the original runs in review order, with the example first."""
        return (self.example,) if self.control is None else (self.example, self.control)


@dataclass(frozen=True)
class FailedCases:
    """One or more reproducible failures from the first execution, in declaration order."""

    runs: tuple[RunResult, *tuple[RunResult, ...]]


type ReviewSelection = ReviewCases | FailedCases
"""The cases to show after verification. Both selections preserve the original runs."""


@dataclass(frozen=True)
class Verification:
    """The finding, its first recorded runs and issues from both executions.

    Story IDs are local to the finding. Keep the record and runs
    together so review can reuse the exact evidence.
    """

    finding: Finding
    """Completion updates the record path and preserves the name."""

    runs: tuple[RunResult, ...]
    """First execution in declaration order. Empty if that execution could not finish."""

    issues: tuple[Issue, ...]
    """All problems observed during verification, in discovery order."""

    @property
    def blockers(self) -> tuple[Issue, ...]:
        """Authoring problems and replay differences that prevent completion and review."""
        return tuple(issue for issue in self.issues if issue.blocks_review)

    @property
    def failures(self) -> tuple[Issue, ...]:
        """Unmet expectations from either execution, including an unstable second run."""
        return tuple(issue for issue in self.issues if issue.kind == "failure")

    def _require_reviewable(self) -> None:
        if blockers := self.blockers:
            raise ValueError("\n".join(f"{issue.kind} · {issue.message}" for issue in blockers))

    def for_review(self) -> ReviewSelection:
        """Select original runs for review. Raise ValueError on any blocker.

        Return all failed stories in declaration order. If all passed,
        return the example followed by the optional control.
        """
        self._require_reviewable()

        failed = [run for run in self.runs if not run.passed]
        match failed:
            case [first, *others]:
                return FailedCases((first, *others))

        by_id = {run.story_id: run for run in self.runs}
        example = by_id[self.finding.example]
        if not self.finding.control:
            return ReviewCases(example)

        control = by_id[self.finding.control]
        return ReviewCases(example, control)


def _finding_kind(path: Path, value: object) -> FindingKind:
    kinds = get_args(FindingKind.__value__)
    match value:
        case str() if value in kinds:
            return cast(FindingKind, value)
        case _:
            raise ValueError(f"{path}: kind must be one of {', '.join(kinds)}.")


def _story_id(path: Path, key: str, value: object) -> str:
    match value:
        case str() if value.strip():
            return value
        case _:
            raise ValueError(f"{path}: {key} needs a nonempty story ID.")


def read_finding(folder: Path) -> Finding:
    """Read a completed or WIP folder, even outside the collection.

    Require finding.md and cases.py without executing the stories.
    The header requires kind and example. An optional control must
    name a different story. Unknown fields raise ValueError.
    """
    path = folder / "finding.md"
    fields, title, summary = _storage.read_record(path)

    if extra := fields.keys() - {"kind", "example", "control"}:
        raise ValueError(f"{path}: unknown fields {sorted(extra)}.")
    kind = _finding_kind(path, fields.get("kind"))
    example = _story_id(path, "example", fields.get("example"))

    control = None
    if "control" in fields:
        control = _story_id(path, "control", fields["control"])
        if control == example:
            raise ValueError(f"{path}: control must name a different case.")

    return Finding(path, title, summary, kind, example, control)


def unfinished() -> list[Path]:
    """List WIP folders by name, including empty or partially written findings."""
    return _storage.unfinished(ROOT)


def finding(name: str) -> Finding:
    """Read one completed record. Unknown or unfinished names raise ValueError."""
    return read_finding(_storage.completed_folder(ROOT, name))


def list_findings() -> list[Finding]:
    """Read completed records in name order, raising on any invalid record."""
    return [finding(name) for name in _storage.completed_names(ROOT)]


def brief() -> str:
    """List each completed finding's name, kind, title and opening paragraph.

    Sort by name and return an empty string for an empty collection.
    """
    return "\n\n".join(
        f"{item.name} · {item.kind.title()}\n{item.title}\n{item.summary}"
        for item in list_findings()
    )


def verify_all() -> list[Issue]:
    """Verify completed findings in name order and collect their issues.

    Report unreadable records and continue. Unexpected errors during
    verification propagate.
    """
    issues = []
    for name in _storage.completed_names(ROOT):
        try:
            item = finding(name)
        except (OSError, ValueError) as error:
            issues.append(Issue(name, "authoring", str(error)))
        else:
            issues.extend(item.verify().issues)
    return issues


def start(name: str) -> Path:
    """Create or resume a WIP folder, preserving existing work.

    Use a name such as "rent-correction". Start with a lowercase letter
    and use lowercase letters, digits and single hyphens between words.
    The wip- prefix is reserved. Use one writer per checkout.

    Reopen completed findings explicitly. Retiring a finding frees its name.
    """
    return _storage.start(ROOT, name)


def reopen(name: str) -> Path:
    """Move a completed finding to WIP, preserving its contents and name.

    Unknown or unfinished names raise ValueError. Use start() to resume WIP.
    """
    return _storage.reopen(ROOT, name)


def complete(folder: Path) -> Verification:
    """Verify the folder from start() or reopen() and remove its WIP prefix.

    Include finding.md, cases.py and optionally notes.md. A blocker raises
    ValueError and leaves the folder in place. Reproducible failed expectations
    remain reviewable. Use the returned Verification for the new finding.path
    and the original runs.
    """
    folder = _storage.prepare_completion(ROOT, folder)
    item = read_finding(folder)

    checked = item.verify()
    checked._require_reviewable()

    # Renaming changes the record's location. Keep the verified runs intact.
    destination = _storage.complete(folder)
    completed = replace(item, path=destination / "finding.md")
    return replace(checked, finding=completed)


def _check_findings() -> int:
    """Print every issue. Return a nonzero exit status only for review blockers."""
    issues = verify_all()
    if not issues:
        print("Completed findings verified.")
        return 0

    for issue in issues:
        label = f"Blocked ({issue.kind})" if issue.blocks_review else "Unmet expectation"
        print(f"{label} in {issue.name}\n{issue.message}")

    return 1 if any(issue.blocks_review for issue in issues) else 0


if __name__ == "__main__":
    raise SystemExit(_check_findings())
