"""Read findings without executing them. Replay trusted drafts before publishing."""

import re
import shutil
import tomllib
from dataclasses import dataclass, replace
from hashlib import sha256
from pathlib import Path
from tempfile import mkdtemp
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from . import catalog

ROOT = Path(__file__).resolve().parents[1] / "exploration"
_AREAS = {"groups", "expenses", "payments", "splits", "settlement"}
_KINDS = ("surprise", "ambiguity", "contradiction", "coverage")
_PRIORITIES = ("normal", "routine")
_SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
_FILES = ("finding.md", "cases.py", "notes.md")


@dataclass(frozen=True)
class Finding:
    """The editable record, addressed by a permanent folder number."""

    number: int
    path: Path
    title: str
    priority: str
    areas: tuple[str, ...]
    kind: str
    example: str
    control: str | None
    expectation_source: str | None
    sections: dict[str, str]

    @property
    def cases(self) -> Path:
        """Return the adjacent declaration file without executing it."""
        return self.path.with_name("cases.py")

    def summary(self) -> str:
        """Return one searchable line for discovery and duplicate checks."""
        tags = ",".join(self.areas)
        return f"{self.number:03d} {self.priority} {self.kind} {tags} | {self.title}"


@dataclass(frozen=True)
class Index:
    """One validated snapshot of records in numeric order."""

    findings: dict[int, Finding]
    next_number: int

    def finding(self, number: int) -> Finding:
        """Look up a current finding regardless of priority."""
        if type(number) is not int or number < 1:
            raise ValueError("Supply a positive item number.")
        if number not in self.findings:
            raise ValueError(f"Unknown item {number:03d}.")
        return self.findings[number]

    def inbox(self, *, routine: bool = False) -> list[Finding]:
        """Show normal items first. Include routine checks on request or if alone."""
        items = list(self.findings.values())
        normal = [f for f in items if f.priority == "normal"]
        if normal and not routine:
            return normal
        return sorted(items, key=lambda f: f.priority)

    def brief(self) -> str:
        """List all evidence for duplicate checks, including routine items."""
        return "\n".join(f.summary() for f in self.findings.values())

    def review_brief(self, *, routine: bool = False) -> str:
        """Give the reviewer evidence to synthesize without saving a list of questions."""
        return "\n".join(
            f"{f.summary()}\n    {' '.join(f.sections['Takeaway'].split())}"
            for f in self.inbox(routine=routine)
        )


def _record(path: Path) -> tuple[dict[str, Any], str, str]:
    text = path.read_text(encoding="utf-8-sig")
    header, end, body = text.removeprefix("+++\n").partition("\n+++\n")
    if not text.startswith("+++\n") or not end:
        raise ValueError(f"{path}: expected TOML between +++ lines.")
    try:
        fields = tomllib.loads(header)
    except tomllib.TOMLDecodeError as error:
        raise ValueError(f"{path}: {error}") from error
    heading, _, contents = body.strip().partition("\n")
    if not heading.startswith("# ") or not heading[2:].strip() or not contents.strip():
        raise ValueError(f"{path}: expected a title and a nonempty story.")
    return fields, heading[2:].strip(), contents.strip()


def _check_keys(path: Path, fields: dict[str, Any], allowed: set[str]) -> None:
    if extra := fields.keys() - allowed:
        raise ValueError(f"{path}: unknown fields {sorted(extra)}.")


def _choice(path: Path, key: str, value: object, choices: tuple[str, ...]) -> str:
    if not isinstance(value, str) or value not in choices:
        raise ValueError(f"{path}: {key} must be one of {', '.join(choices)}.")
    return value


def _areas(path: Path, values: object) -> tuple[str, ...]:
    if (
        not isinstance(values, list)
        or not values
        or any(not isinstance(v, str) or v not in _AREAS for v in values)
    ):
        raise ValueError(f"{path}: areas must come from {sorted(_AREAS)}.")
    if len(values) != len(set(values)):
        raise ValueError(f"{path}: duplicate areas.")
    return tuple(sorted(values))


def _story_id(path: Path, key: str, value: object) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{path}: {key} needs a nonempty story ID.")
    return value


def read_finding(folder: Path) -> Finding:
    """Read one finding or staged draft without loading its declarations."""
    match = re.fullmatch(rf"([0-9]{{3,}})-{_SLUG}", folder.name)
    if not match or not folder.is_dir() or int(match[1]) < 1 or match[1] != f"{int(match[1]):03d}":
        raise ValueError(f"{folder}: expected a folder like 001-short-name.")
    number = int(match[1])
    path = folder / "finding.md"
    if not path.is_file() or not (folder / "cases.py").is_file():
        raise ValueError(f"{folder}: expected finding.md and cases.py.")
    fields, title, body = _record(path)
    _check_keys(
        path,
        fields,
        {
            "priority",
            "areas",
            "kind",
            "example",
            "control",
            "expectation_source",
        },
    )
    priority = _choice(path, "priority", fields.get("priority", "normal"), _PRIORITIES)

    required = ["Rule", "Comparison", "Limit", "Takeaway"]
    source = None
    if "expectation_source" in fields:
        source = _choice(
            path,
            "expectation_source",
            fields["expectation_source"],
            ("independent", "author", "retrospective"),
        )
        required.insert(0, "Expectation")
    story, *parts = re.split(r"^## ", body, flags=re.MULTILINE)
    sections = {"Story": story.strip()}
    headings = []
    for part in parts:
        name, _, text = part.partition("\n")
        headings.append(name.strip())
        sections[name.strip()] = text.strip()
    if headings != required or not all(sections.values()):
        raise ValueError(f"{path}: expected a story then nonempty sections {required} in order.")
    example = _story_id(path, "example", fields.get("example"))
    control = _story_id(path, "control", fields["control"]) if "control" in fields else None
    if control == example:
        raise ValueError(f"{path}: control must name a different case.")
    return Finding(
        number,
        path,
        title,
        priority,
        _areas(path, fields.get("areas")),
        _choice(path, "kind", fields.get("kind"), _KINDS),
        example,
        control,
        source,
        sections,
    )


def read_index() -> Index:
    """Check active records and reserve numbers even after the last finding retires."""
    findings: dict[int, Finding] = {}
    for folder in sorted((ROOT / "findings").glob("*")):
        if folder.name == "__pycache__":
            continue
        if folder.suffix == ".previous":
            live = folder.with_suffix("")
            if not live.exists():
                raise ValueError(f"Interrupted publication. Restore {folder} to {live.name}.")
            raise ValueError(f"Check {live} before removing its leftover backup {folder.name}.")
        item = read_finding(folder)
        if item.number in findings:
            raise ValueError(f"{folder}: duplicate inbox number {item.number}.")
        findings[item.number] = item

    counter = ROOT / "last-number"
    last = counter.read_text(encoding="ascii").strip() if counter.exists() else "0"
    if not last.isdecimal():
        raise ValueError(f"{counter}: expected the last issued finding number.")
    next_number = max(int(last), max(findings, default=0)) + 1
    return Index(dict(sorted(findings.items())), next_number)


def case_files(*, priority: str | None = None) -> dict[int, Path]:
    """List active case files by number, optionally filtering by priority."""
    if priority is not None:
        _choice(ROOT, "priority", priority, _PRIORITIES)
    return {
        n: f.cases
        for n, f in read_index().findings.items()
        if priority is None or f.priority == priority
    }


def validate_records() -> None:
    """Check the research catalog without running cases."""
    read_index()


def _version(folder: Path) -> str:
    """Identify the exact files an extension was based on, including review notes."""
    if folder.is_symlink() or folder.is_junction():
        raise ValueError(f"Expected a local finding directory: {folder}")
    version = sha256(folder.name.encode())
    for path in sorted(folder.iterdir()):
        if path.name not in _FILES or path.is_symlink() or not path.is_file():
            raise ValueError(f"Unexpected file in finding: {path}")
        version.update(path.name.encode())
        version.update(sha256(path.read_bytes()).digest())
    return version.hexdigest()[:16]


def draft(target: str | int) -> Path:
    """Start a new slug or copy a numbered finding into disposable scratch space.

    The returned directory works across Python invocations. A new draft's
    provisional number is assigned permanently only when published.
    """
    index = read_index()
    drafts = ROOT / "scratch" / "drafts"
    drafts.mkdir(parents=True, exist_ok=True)
    if isinstance(target, str):
        if not re.fullmatch(_SLUG, target):
            raise ValueError("Supply a lowercase finding slug.")
        folder = Path(mkdtemp(dir=drafts, prefix="new-")) / f"{index.next_number:03d}-{target}"
        folder.mkdir()
        return folder

    source = index.finding(target).path.parent
    parent = Path(mkdtemp(dir=drafts, prefix=f"{_version(source)}-"))
    return shutil.copytree(source, parent / source.name)


def _replace_finding(folder: Path, destination: Path, base: str) -> None:
    """Keep the original beside its replacement until the swap succeeds.

    Windows cannot replace a nonempty directory in one rename. If the process
    is killed between renames, the previous finding stays outside disposable
    scratch space and read_index flags it for recovery.
    """
    if not destination.is_dir() or _version(destination) != base:
        raise ValueError(f"{destination.name} changed or retired. Start a fresh draft.")
    previous = destination.with_suffix(".previous")
    try:
        destination.rename(previous)
        folder.rename(destination)
    finally:
        if previous.exists() and not destination.exists():
            previous.rename(destination)
    for name in _FILES:
        (previous / name).unlink(missing_ok=True)
    previous.rmdir()


def publish(folder: Path) -> catalog.Verification:
    """Replay a trusted draft twice and publish it for review. Use one writer per checkout.

    Malformed or unstable evidence stays in scratch. Reproducible failed
    expectations are published with their traces in the returned verification.
    """
    from . import catalog

    folder = folder.resolve()
    if folder.parent.parent != ROOT / "scratch" / "drafts":
        raise ValueError("Publish a directory returned by research.draft().")
    base = folder.parent.name.partition("-")[0]
    version = _version(folder)
    item = read_finding(folder)
    index = read_index()
    if base == "new":
        item = replace(item, number=index.next_number)
    destination = ROOT / "findings" / f"{item.number:03d}-{folder.name.partition('-')[2]}"

    checked = catalog.verify_draft(item, index)
    if problems := [issue.message for issue in checked.issues if issue.kind != "failure"]:
        raise ValueError("\n".join(problems))
    if _version(folder) != version:
        raise ValueError("Draft changed during verification.")

    if base == "new":
        if read_index().next_number != item.number or destination.exists():
            raise ValueError("The inbox changed during verification. Check it and publish again.")
        destination.parent.mkdir(exist_ok=True)
        # Reserve before the rename so even an interruption cannot reuse an issued ID.
        counter = folder.parent / "last-number"
        counter.write_text(f"{item.number}\n", encoding="ascii", newline="\n")
        counter.replace(ROOT / "last-number")
        folder.rename(destination)
    else:
        _replace_finding(folder, destination, base)

    folder.parent.rmdir()
    return replace(checked, index=read_index())
