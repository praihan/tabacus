"""Read completed findings and verify work in progress before numbering it."""

import re
import tomllib
from collections.abc import Sequence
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
    """An editable record. New work has no number until completion."""

    number: int | None
    path: Path
    title: str
    summary: str
    kind: str
    example: str
    control: str | None

    @property
    def reference(self) -> str:
        """Identify a replay before and after the finding gets a permanent number."""
        return self.path.parent.name if self.number is None else f"{self.number:03d}"

    @property
    def cases(self) -> Path:
        """Return the adjacent declaration file without executing it."""
        return self.path.with_name("cases.py")

    def replay(self) -> list[RunResult]:
        """Run only this finding's trusted cases, in declaration order."""
        return replay.run_file(self.cases)

    def _selected(self, runs: Sequence[RunResult]) -> list[RunResult]:
        """Resolve the example and control even if an unrelated variation failed."""
        by_id = {r.story_id: r for r in runs}
        if len(by_id) != len(runs):
            raise ValueError("Select results from each finding separately before combining them.")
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
        return selected

    def for_review(self, runs: Sequence[RunResult], *, qualify: bool = False) -> list[RunResult]:
        """Show failures first, otherwise the example and control in that order.

        For a comparison across findings, use qualify=True on each selection.
        Only the presentation IDs change. The original steps retain their source IDs.
        """
        selected = [r for r in runs if not r.passed] or self._selected(runs)
        if qualify:
            return [replace(r, story_id=f"{self.reference}/{r.story_id}") for r in selected]
        return selected

    def verify(self) -> Verification:
        """Replay twice, including a fresh load, and check the evidence for review."""
        runs: list[RunResult] = []
        issues: list[Issue] = []
        try:
            runs = self.replay()
            for result in runs:
                if not result.passed:
                    issues.append(Issue(self.number, "failure", render_failure(result)))
                elif not any(
                    isinstance(s.observation, Comparison) or isinstance(s.step, Rejects)
                    for s in result.steps
                ):
                    message = f"{result.story_id} has no assertion or rejection."
                    issues.append(Issue(self.number, "authoring", message))
            repeated = self.replay()
            if change := replay.first_difference(runs, repeated):
                issues.append(Issue(self.number, "unstable", change))
                for result in repeated:
                    if not result.passed:
                        failure = Issue(self.number, "failure", render_failure(result))
                        if failure not in issues:
                            issues.append(failure)
            self._selected(runs)
        except Exception as error:  # noqa: BLE001 - isolate broken declarations across findings
            message = f"{self.cases.parent.name}: {type(error).__name__}: {error}"
            issues.append(Issue(self.number, "authoring", message))
        return Verification(self, runs, issues)


@dataclass(frozen=True)
class Issue:
    """A failed expectation, an authoring problem or a difference between replays."""

    number: int | None
    kind: Literal["failure", "authoring", "unstable"]
    message: str


@dataclass(frozen=True)
class Verification:
    """One finding and the original replay, including any failing checks."""

    finding: Finding
    runs: list[RunResult]
    issues: list[Issue]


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
    """Read one completed or unfinished finding without running its cases."""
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
    """List working directories even if their files are missing or incomplete."""
    return sorted(folder for folder in (ROOT / "findings").glob("WIP-*") if folder.is_dir())


def finding(number: int) -> Finding:
    """Read one completed finding without opening any other record or the counter."""
    folder = _numbered_folder(number)
    if folder.name.startswith("WIP-"):
        raise ValueError(f"Item {number:03d} is in progress at {folder}.")
    return read_finding(folder)


def list_findings() -> list[Finding]:
    """Read completed findings in number order without executing its cases."""
    return [read_finding(folder) for folder in _folders().values()]


def brief() -> str:
    """Summarize completed findings for discovery and review in the same order."""
    return "\n\n".join(
        f"{item.reference} · {item.kind.title()}\n{item.title}\n{item.summary}"
        for item in list_findings()
    )


def verify_all() -> list[Issue]:
    """Check completed findings twice in number order and collect only its issues."""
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
    """Start or resume a new slug or a numbered extension in place. Use one writer."""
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
    """Verify one WIP folder twice and rename it. Keep reproducible failures for review."""
    if folder.parent.resolve() != ROOT / "findings" or not folder.name.startswith("WIP-"):
        raise ValueError("Complete a WIP folder returned by research.start().")
    folder = ROOT / "findings" / folder.name
    item = read_finding(folder)
    for path in folder.iterdir():
        if path.name not in _FILES or path.is_symlink() or not path.is_file():
            raise ValueError(f"Unexpected file in finding: {path}")

    folders = _folders(include_wip=True)
    checked = item.verify()
    if problems := [
        f"{issue.kind} · {issue.message}" for issue in checked.issues if issue.kind != "failure"
    ]:
        raise ValueError("\n".join(problems))

    name = folder.name.removeprefix("WIP-")
    number = item.number
    if number is None:
        number = _next_number(folders)
        name = f"{number:03d}-{name}"
    destination = folder.rename(folder.with_name(name))
    if item.number is None:
        (ROOT / "last-number").write_text(f"{number}\n", encoding="ascii", newline="\n")
    return Verification(
        replace(item, number=number, path=destination / "finding.md"),
        checked.runs,
        [replace(issue, number=number) for issue in checked.issues],
    )
