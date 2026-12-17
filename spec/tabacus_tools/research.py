"""Manage research findings from the first observation through review.

Each folder holds one finding and its Casebook stories. A WIP- prefix
keeps a finding out of review. The folder name without that prefix
identifies the finding throughout editing and review.

Reading a finding does not run its stories. Verify only trusted files
because verification executes cases.py twice.
"""

import re
import tomllib
from collections.abc import Iterator
from dataclasses import dataclass, replace
from pathlib import Path
from traceback import format_exception_only
from typing import Literal, cast, get_args

from casebook.reporting import render_failure
from casebook.results import CheckResult, Rejected, RunResult

from . import replay

ROOT = Path(__file__).resolve().parents[1] / "exploration"
_WIP = "WIP-"
_FILES = ("finding.md", "cases.py", "notes.md")

type FindingKind = Literal["surprise", "ambiguity", "contradiction", "coverage"]
"""Category of a research finding, as recorded in the TOML header."""


@dataclass(frozen=True)
class Finding:
    """The written record of one consequence of the Tabacus rules.

    The record reflects finding.md at the time it was read. Read it again
    after editing the text. Verification loads the current cases.py.
    """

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
        return self.path.parent.name.removeprefix(_WIP)

    @property
    def cases(self) -> Path:
        """Return the path to the adjacent cases.py without executing it."""
        return self.path.with_name("cases.py")

    def _run_cases(self) -> tuple[RunResult, ...] | Issue:
        """Keep the exception handler around the authored code and preserve Casebook notes."""
        try:
            runs = replay.run_file(self.cases)
        except Exception as error:  # noqa: BLE001 - isolate errors in authored stories
            detail = "".join(format_exception_only(error)).rstrip()
            return Issue(self.name, "authoring", f"{self.path.parent.name}/cases.py: {detail}")
        return tuple(runs)

    def _check_evidence(self, runs: tuple[RunResult, ...]) -> Iterator[Issue]:
        """A passing story must check a fact or demonstrate an expected rejection."""
        for run in runs:
            if not run.passed:
                yield Issue(self.name, "failure", render_failure(run))
            elif not any(
                isinstance(step, CheckResult) or isinstance(step.observation, Rejected)
                for step in run.steps
            ):
                yield Issue(
                    self.name, "authoring", f"{run.story_id} has no assertion or rejection."
                )

    def _check_reproducibility(self, runs: tuple[RunResult, ...]) -> Iterator[Issue]:
        """Report the first difference and failed expectations from an unstable replay."""
        repeated = self._run_cases()
        if isinstance(repeated, Issue):
            yield repeated
        elif change := replay.first_difference(runs, repeated):
            yield Issue(self.name, "unstable", change)
            for run in repeated:
                if not run.passed:
                    yield Issue(self.name, "failure", render_failure(run))

    @property
    def _review_ids(self) -> tuple[str, ...]:
        return (self.example,) if self.control is None else (self.example, self.control)

    def _check_references(self, runs: tuple[RunResult, ...]) -> Iterator[Issue]:
        """Check both references even when another story failed."""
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
        """Check whether this finding can be reproduced and reviewed.

        Run the stories twice from fresh declarations and report the first
        difference. Each passing story needs an assertion or an expected
        rejection. A passing example or control also needs a focus.

        Keep the first execution even if the second fails. Errors while
        loading or running a story become authoring issues with any
        Casebook step details. Errors in the checks themselves propagate.

        A reproducible failed expectation is evidence for review.
        Verification leaves the finding in its current folder.
        """
        runs = self._run_cases()
        if isinstance(runs, Issue):
            return Verification(self, (), (runs,))

        issues = list(self._check_evidence(runs))
        # A failure may appear on both runs even when another story changed.
        for issue in self._check_reproducibility(runs):
            if issue not in issues:
                issues.append(issue)
        issues.extend(self._check_references(runs))
        return Verification(self, runs, tuple(issues))


@dataclass(frozen=True)
class Issue:
    """One problem observed while reading or verifying a finding."""

    name: str
    """The finding name, or the offending folder name if discovery failed."""

    kind: Literal["failure", "authoring", "unstable"]
    """A failure records an unmet expectation. An authoring issue identifies
    a problem with the record or stories. An unstable replay means the
    two executions differed.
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
    """The outcome of checking one finding, including unsuccessful checks.

    Story IDs are local to a finding. Keeping the record and its runs
    together lets review and rendering use the same evidence without
    reopening files or matching IDs across findings.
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
        """Select original results from this verification without rerunning them.

        Blockers raise ValueError and leave the original runs available for
        diagnosis. Any reproducible failure selects FailedCases, including
        failures outside the example and control. When every story passes,
        ReviewCases identifies the example and optional control by name.
        Use selection.runs to iterate over either selection.
        """
        self._require_reviewable()
        match [run for run in self.runs if not run.passed]:
            case [first, *others]:
                return FailedCases((first, *others))
        by_id = {run.story_id: run for run in self.runs}
        control = self.finding.control
        return ReviewCases(by_id[self.finding.example], by_id[control] if control else None)


def _record(path: Path) -> tuple[dict[str, object], str, str]:
    """Read the front matter, title and opening paragraph. Leave the body to the reader."""
    text = path.read_text(encoding="utf-8-sig")
    header, end, body = text.removeprefix("+++\n").partition("\n+++\n")
    if not text.startswith("+++\n") or not end:
        raise ValueError(f"{path}: expected TOML between +++ lines.")
    try:
        fields = tomllib.loads(header)
    except tomllib.TOMLDecodeError as error:
        raise ValueError(f"{path}: {error}") from error
    if extra := fields.keys() - {"kind", "example", "control"}:
        raise ValueError(f"{path}: unknown fields {sorted(extra)}.")

    heading, _, contents = body.strip().partition("\n")
    if not heading.startswith("# ") or not heading[2:].strip():
        raise ValueError(f"{path}: expected a title starting with '# '.")
    paragraph = []
    for line in contents.strip().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            break
        paragraph.extend(line.split())
    if not paragraph:
        raise ValueError(f"{path}: expected an opening summary below the title.")
    return fields, heading[2:].strip(), " ".join(paragraph)


def _finding_kind(path: Path, value: object) -> FindingKind:
    kinds = get_args(FindingKind.__value__)
    if not isinstance(value, str) or value not in kinds:
        raise ValueError(f"{path}: kind must be one of {', '.join(kinds)}.")
    return cast(FindingKind, value)


def _story_id(path: Path, key: str, value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path}: {key} needs a nonempty story ID.")
    return value


def _validate_name(name: str) -> None:
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", name):
        raise ValueError(f"Invalid finding name {name!r}. Use lowercase words joined by hyphens.")
    if name.startswith(_WIP.lower()):
        raise ValueError(f"Invalid finding name {name!r}. The wip- prefix is reserved.")


def _check_folder(folder: Path) -> None:
    if folder.is_symlink() or folder.is_junction() or not folder.is_dir():
        raise ValueError(f"{folder}: expected a local finding directory.")


def read_finding(folder: Path) -> Finding:
    """Read a completed or unfinished finding directly from its folder.

    The folder may be outside the collection. Both finding.md and
    cases.py must exist. Only the written record is read. The name
    comes from the folder, even when the finding is in progress.
    """
    _check_folder(folder)
    _validate_name(folder.name.removeprefix(_WIP))
    path = folder / "finding.md"
    if not path.is_file() or not (folder / "cases.py").is_file():
        raise ValueError(f"{folder}: expected finding.md and cases.py.")
    fields, title, summary = _record(path)
    kind = _finding_kind(path, fields.get("kind"))
    example = _story_id(path, "example", fields.get("example"))
    control = _story_id(path, "control", fields["control"]) if "control" in fields else None
    if control == example:
        raise ValueError(f"{path}: control must name a different case.")
    return Finding(path, title, summary, kind, example, control)


def _paths(name: str, *, expect_completed: bool) -> tuple[Path, Path]:
    """Resolve the ready and WIP paths. Only reads and reopening require a completed finding."""
    _validate_name(name)
    ready = ROOT / "findings" / name
    working = ready.with_name(_WIP + name)
    match ready.exists(follow_symlinks=False), working.exists(follow_symlinks=False):
        case True, True:
            raise ValueError(f"Conflicting finding folders: {ready} and {working}.")
        case True, False if not expect_completed:
            raise ValueError(f"Finding {name!r} already exists. Use research.reopen({name!r}).")
        case False, True if expect_completed:
            raise ValueError(f"Finding {name!r} is in progress at {working}.")
        case False, False if expect_completed:
            raise ValueError(f"Unknown finding {name!r}.")
    return ready, working


def _completed_names() -> list[str]:
    return sorted(
        path.name
        for path in (ROOT / "findings").glob("*")
        if path.name != "__pycache__" and not path.name.startswith(_WIP)
    )


def unfinished() -> list[Path]:
    """Return WIP folders in name order without reading their contents.

    Even an empty folder or a partially written record can be found
    and resumed after an interruption.
    """
    return sorted(
        folder
        for folder in (ROOT / "findings").glob(f"{_WIP}*", case_sensitive=True)
        if folder.is_dir()
    )


def finding(name: str) -> Finding:
    """Read one completed finding by name without running any stories.

    Raise ValueError for an unknown or unfinished finding. Other
    findings do not need to be readable.
    """
    ready, _ = _paths(name, expect_completed=True)
    return read_finding(ready)


def list_findings() -> list[Finding]:
    """Read completed records in alphabetical order by name without executing stories.

    Skip work in progress. An invalid completed record raises an error
    so it cannot silently disappear from review.
    """
    return [finding(name) for name in _completed_names()]


def brief() -> str:
    """Summarize completed findings in alphabetical order by name.

    Each entry gives the name, kind, title and opening paragraph.
    Exploration and review share this overview. An empty collection
    produces an empty string.
    """
    return "\n\n".join(
        f"{item.name} · {item.kind.title()}\n{item.title}\n{item.summary}"
        for item in list_findings()
    )


def verify_all() -> list[Issue]:
    """Check completed findings in alphabetical order by name and return their issues.

    Verify each finding independently. A broken record or story is
    reported alongside issues from the other findings. Skip WIP folders,
    whose contents may still be incomplete. Unexpected errors in the
    verification checks propagate so callers know the scan did not finish.
    """
    issues = []
    for name in _completed_names():
        try:
            item = finding(name)
        except (OSError, ValueError) as error:
            issues.append(Issue(name, "authoring", str(error)))
        else:
            issues.extend(item.verify().issues)
    return issues


def start(name: str) -> Path:
    """Create or resume a WIP folder, preserving any existing work.

    Use a short name such as "rent-correction". Begin with a lowercase
    letter and use lowercase letters, digits and single hyphens.
    The wip- prefix is reserved so that a completed finding cannot
    match a WIP folder on case-insensitive filesystems.

    Names are unique among current findings. Retiring a finding frees
    its name. Use one writer per checkout.

    A completed finding stays in review until explicitly reopened.
    """
    _, working = _paths(name, expect_completed=False)
    if working.exists(follow_symlinks=False):
        _check_folder(working)
    else:
        working.mkdir(parents=True)
    return working


def reopen(name: str) -> Path:
    """Withdraw a completed finding for editing and return its WIP folder.

    Renaming the folder preserves the finding name, stories and notes.
    An unknown or unfinished name raises ValueError. Use start(name)
    to resume work already in progress.
    """
    ready, working = _paths(name, expect_completed=True)
    _check_folder(ready)
    return ready.rename(working)


def complete(folder: Path) -> Verification:
    """Verify one WIP folder and make the finding available for review.

    Use the folder returned by start or reopen. It must contain finding.md
    and cases.py and may also contain notes.md. Completion removes WIP-
    from the folder name. Use the returned finding.path after the rename.

    An authoring problem or inconsistent replay raises ValueError and
    leaves the work in place. A reproducible failed expectation goes to
    review with its evidence intact. Inspect the returned failures.
    """
    if folder.parent.resolve() != ROOT / "findings" or not folder.name.startswith(_WIP):
        raise ValueError("Complete a WIP folder returned by research.start() or research.reopen().")
    destination, folder = _paths(folder.name.removeprefix(_WIP), expect_completed=False)
    item = read_finding(folder)
    for path in folder.iterdir():
        if path.name not in _FILES or path.is_symlink() or not path.is_file():
            raise ValueError(f"Unexpected file in finding: {path}")

    checked = item.verify()
    checked._require_reviewable()
    folder.rename(destination)
    return replace(checked, finding=replace(item, path=destination / "finding.md"))


def _check_findings() -> int:
    """Show all issues and fail verification only when review is blocked."""
    issues = verify_all()
    if not issues:
        print("Completed findings verified.")
    for issue in issues:
        label = f"Blocked ({issue.kind})" if issue.blocks_review else "Unmet expectation"
        print(f"{label} in {issue.name}\n{issue.message}")
    return int(any(issue.blocks_review for issue in issues))


if __name__ == "__main__":
    raise SystemExit(_check_findings())
