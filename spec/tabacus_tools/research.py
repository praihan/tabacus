"""Manage research findings from the first observation through review.

Each folder holds one finding and its Casebook stories. A WIP- prefix
keeps a finding out of review. Completed findings appear in the brief
under their permanent numbers.

Reading a finding does not run its stories. Verify only trusted files
because verification executes cases.py twice.
"""

import re
import tomllib
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Literal

from casebook.declaration.expectations import Rejects
from casebook.reporting import render_failure
from casebook.results import Comparison, RunResult

from . import replay

ROOT = Path(__file__).resolve().parents[1] / "exploration"
_KINDS = ("surprise", "ambiguity", "contradiction", "coverage")
_SLUG = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
_FILES = ("finding.md", "cases.py", "notes.md")


@dataclass(frozen=True)
class Finding:
    """The written record of one consequence of the Tabacus rules.

    The record reflects finding.md at the time it was read. Read it again
    after editing the text. Verification loads the current cases.py.
    """

    number: int | None
    """Permanent number, or None until a new finding is first completed."""

    path: Path
    """Path to finding.md when read. After a folder rename, use the updated record."""

    title: str
    summary: str
    """Opening paragraph used in the review brief, with wrapped lines joined."""

    kind: str
    """Category from the record, one of surprise, ambiguity, contradiction or coverage."""

    example: str
    """Local ID of the story that demonstrates the consequence."""

    control: str | None
    """Local ID of a second story that clarifies the comparison, if present."""

    @property
    def reference(self) -> str:
        """Identify this finding in a walkthrough.

        A numbered finding uses at least three digits, including during
        revisions. New work uses the WIP folder name until completion.
        """
        return self.path.parent.name if self.number is None else f"{self.number:03d}"

    @property
    def cases(self) -> Path:
        """Return the path to the adjacent cases.py without executing it."""
        return self.path.with_name("cases.py")

    def _example_and_control(self, runs: tuple[RunResult, ...]) -> tuple[RunResult, ...]:
        """Resolve both references even when a different story failed."""
        by_id = {run.story_id: run for run in runs}
        selected = []
        for story_id in (self.example, self.control):
            if story_id is None:
                continue
            if story_id not in by_id:
                raise ValueError(f"Unknown case {story_id!r} for {self.reference}.")
            result = by_id[story_id]
            if result.passed and result.focus is None:
                raise ValueError(f"{story_id} needs a focus for finding {self.reference}.")
            selected.append(result)
        return tuple(selected)

    def verify(self) -> Verification:
        """Check whether this finding can be reproduced and reviewed.

        Run the stories twice from fresh declarations and report the first
        difference. Each passing story needs an assertion or an expected
        rejection. A passing example or control also needs a focus.

        Keep the first execution for inspection, even if the second
        fails. A reproducible failed expectation is evidence for review.
        Verification leaves the finding in its current folder.
        """
        runs: tuple[RunResult, ...] = ()
        issues: list[Issue] = []
        try:
            runs = tuple(replay.run_file(self.cases))
            for result in runs:
                if not result.passed:
                    issues.append(Issue(self.number, "failure", render_failure(result)))
                elif not any(
                    isinstance(s.observation, Comparison) or isinstance(s.step, Rejects)
                    for s in result.steps
                ):
                    message = f"{result.story_id} has no assertion or rejection."
                    issues.append(Issue(self.number, "authoring", message))
            repeated = replay.run_file(self.cases)
            if change := replay.first_difference(runs, repeated):
                issues.append(Issue(self.number, "unstable", change))
                for result in repeated:
                    if not result.passed:
                        failure = Issue(self.number, "failure", render_failure(result))
                        if failure not in issues:
                            issues.append(failure)
            self._example_and_control(runs)
        except Exception as error:  # noqa: BLE001 - isolate broken declarations across findings
            message = f"{self.cases.parent.name}: {type(error).__name__}: {error}"
            issues.append(Issue(self.number, "authoring", message))
        return Verification(self, runs, tuple(issues))


@dataclass(frozen=True)
class Issue:
    """One problem observed while reading or verifying a finding."""

    number: int | None
    """The finding's permanent number, if it has one."""

    kind: Literal["failure", "authoring", "unstable"]
    """A failure records an unmet expectation. An authoring issue identifies
    a problem with the record or stories. An unstable replay means the
    two executions differed.
    """

    message: str


@dataclass(frozen=True)
class Verification:
    """The outcome of checking one finding, including unsuccessful checks.

    Story IDs are local to a finding. Keeping the record and its runs
    together lets review and rendering use the same evidence without
    reopening files or matching IDs across findings.
    """

    finding: Finding
    """The record being checked. After completion this uses the new path and number."""

    runs: tuple[RunResult, ...]
    """First execution in declaration order. Empty if that execution could not finish."""

    issues: tuple[Issue, ...]
    """All problems observed during verification, in discovery order."""

    @property
    def blockers(self) -> tuple[Issue, ...]:
        """Authoring problems and replay differences that prevent completion and review."""
        return tuple(issue for issue in self.issues if issue.kind != "failure")

    @property
    def failures(self) -> tuple[Issue, ...]:
        """Unmet expectations from either execution, including an unstable second run."""
        return tuple(issue for issue in self.issues if issue.kind == "failure")

    def _require_reviewable(self) -> None:
        if blockers := self.blockers:
            raise ValueError("\n".join(f"{issue.kind} · {issue.message}" for issue in blockers))

    def for_review(self) -> tuple[RunResult, ...]:
        """Select original results from this verification without rerunning them.

        Blockers raise ValueError. The original runs remain available for
        diagnosis. Otherwise return only failed stories in declaration
        order, or the example followed by its optional control if all pass.
        Story IDs remain local to this finding even in a comparison.
        """
        self._require_reviewable()
        failed = tuple(run for run in self.runs if not run.passed)
        return failed or self.finding._example_and_control(self.runs)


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


def _story_id(path: Path, key: str, value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path}: {key} needs a nonempty story ID.")
    return value


def _folder_number(folder: Path) -> int | None:
    """Return the permanent number, or None for a new WIP folder."""
    if folder.is_symlink() or folder.is_junction() or not folder.is_dir():
        raise ValueError(f"{folder}: expected a local finding directory.")
    if re.fullmatch(rf"WIP-{_SLUG}", folder.name):
        return None
    match = re.fullmatch(r"(?:WIP-)?([0-9]{3,})-[a-z0-9]+(?:-[a-z0-9]+)*", folder.name)
    if not match or int(match[1]) < 1 or match[1] != f"{int(match[1]):03d}":
        raise ValueError(f"{folder}: expected a folder like 001-short-name or WIP-short-name.")
    return int(match[1])


def read_finding(folder: Path) -> Finding:
    """Read a completed or unfinished finding directly from its folder.

    The folder may be outside the collection if it retains its name.
    Both finding.md and cases.py must exist. Only the written record is
    read, so no other findings or numbering information are needed.
    """
    number = _folder_number(folder)
    path = folder / "finding.md"
    if not path.is_file() or not (folder / "cases.py").is_file():
        raise ValueError(f"{folder}: expected finding.md and cases.py.")
    fields, title, summary = _record(path)
    kind = fields.get("kind")
    if not isinstance(kind, str) or kind not in _KINDS:
        raise ValueError(f"{path}: kind must be one of {', '.join(_KINDS)}.")
    example = _story_id(path, "example", fields.get("example"))
    control = _story_id(path, "control", fields["control"]) if "control" in fields else None
    if control == example:
        raise ValueError(f"{path}: control must name a different case.")
    return Finding(number, path, title, summary, kind, example, control)


def _folders(*, include_wip: bool = False, only: int | None = None) -> dict[int, Path]:
    """Find numbered folders without opening records. Extensions keep their number."""
    folders: dict[int, Path] = {}
    for folder in (ROOT / "findings").glob("*"):
        name = folder.name
        if name == "__pycache__" or (name.startswith("WIP-") and not include_wip):
            continue
        if only is not None and not name.removeprefix("WIP-").startswith(f"{only:03d}-"):
            continue
        number = _folder_number(folder)
        if number is None:
            continue
        if number in folders:
            raise ValueError(f"{folder}: duplicate inbox number {number}.")
        folders[number] = folder
    return dict(sorted(folders.items()))


def _numbered_folder(number: int) -> Path:
    if type(number) is not int or number < 1:
        raise ValueError("Supply a positive item number.")
    folder = _folders(only=number, include_wip=True).get(number)
    if folder is None:
        raise ValueError(f"Unknown item {number:03d}.")
    return folder


def unfinished() -> list[Path]:
    """Return WIP folders in name order without reading their contents.

    Even an empty folder or a partially written record can be found
    and resumed after an interruption.
    """
    return sorted(folder for folder in (ROOT / "findings").glob("WIP-*") if folder.is_dir())


def finding(number: int) -> Finding:
    """Read one completed finding by its permanent number.

    Raise ValueError if the number is unknown or the finding is in
    progress. Other findings' records and stories are never loaded.
    """
    folder = _numbered_folder(number)
    if folder.name.startswith("WIP-"):
        raise ValueError(f"Item {number:03d} is in progress at {folder}.")
    return read_finding(folder)


def list_findings() -> list[Finding]:
    """Read completed records in number order without executing stories.

    Skip work in progress. An invalid completed record raises an error
    so it cannot silently disappear from review.
    """
    return [read_finding(folder) for folder in _folders().values()]


def brief() -> str:
    """Summarize completed findings in number order.

    Each entry gives the reference, kind, title and opening paragraph.
    Exploration and review share this overview. An empty collection
    produces an empty string.
    """
    return "\n\n".join(
        f"{item.reference} · {item.kind.title()}\n{item.title}\n{item.summary}"
        for item in list_findings()
    )


def verify_all() -> list[Issue]:
    """Check completed findings in number order and return their issues.

    Verify each finding independently. A broken record or story is
    reported alongside issues from the other findings. Skip WIP folders,
    whose contents may still be incomplete.
    """
    issues = []
    for number, folder in _folders().items():
        try:
            item = read_finding(folder)
        except (OSError, ValueError) as error:
            issues.append(Issue(number, "authoring", str(error)))
        else:
            issues.extend(item.verify().issues)
    return issues


def start(target: str | int) -> Path:
    """Start or resume work on a finding and return the folder to edit.

    Use a slug such as "rent-correction" for new work. Use a permanent
    number to reopen an existing finding. Repeating either call while
    work is in progress preserves the existing files.

    Reopening renames the folder in place. The finding keeps its number
    and notes and leaves review until completion. Use one writer per
    checkout.
    """
    if isinstance(target, int):
        folder = _numbered_folder(target)
        if folder.name.startswith("WIP-"):
            return folder
        return folder.rename(folder.with_name(f"WIP-{folder.name}"))

    if not isinstance(target, str) or not re.fullmatch(_SLUG, target):
        raise ValueError("Supply a lowercase slug beginning with a letter.")
    for number, folder in _folders(include_wip=True).items():
        if folder.name.removeprefix("WIP-").partition("-")[2] == target:
            raise ValueError(f"{target} already exists. Use research.start({number}) to extend it.")
    folder = ROOT / "findings" / f"WIP-{target}"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _next_number(folders: dict[int, Path]) -> int:
    counter = ROOT / "last-number"
    last = counter.read_text(encoding="ascii").strip() if counter.exists() else "0"
    if not last.isdecimal():
        raise ValueError(f"{counter}: expected the last issued finding number.")
    return max(int(last), max(folders, default=0)) + 1


def complete(folder: Path) -> Verification:
    """Verify a WIP folder and make the finding available for review.

    Use the folder returned by start. It must contain finding.md and
    cases.py and may also contain notes.md. New findings receive numbers
    in completion order. Reopened findings keep their numbers. After the
    rename, use the returned verification's finding.path.

    An authoring problem or inconsistent replay raises ValueError and
    leaves the work in place. A reproducible failed expectation goes to
    review with its evidence intact. Inspect failures on the returned
    verification even after successful completion.
    """
    if folder.parent.resolve() != ROOT / "findings" or not folder.name.startswith("WIP-"):
        raise ValueError("Complete a WIP folder returned by research.start().")
    folder = ROOT / "findings" / folder.name
    item = read_finding(folder)
    for path in folder.iterdir():
        if path.name not in _FILES or path.is_symlink() or not path.is_file():
            raise ValueError(f"Unexpected file in finding: {path}")

    folders = _folders(include_wip=True)
    checked = item.verify()
    checked._require_reviewable()

    name = folder.name.removeprefix("WIP-")
    number = item.number
    if number is None:
        number = _next_number(folders)
        name = f"{number:03d}-{name}"
    destination = folder.rename(folder.with_name(name))
    if item.number is None:
        (ROOT / "last-number").write_text(f"{number}\n", encoding="ascii", newline="\n")
    return replace(
        checked,
        finding=replace(item, number=number, path=destination / "finding.md"),
        issues=tuple(replace(issue, number=number) for issue in checked.issues),
    )
