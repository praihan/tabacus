"""Read the unresolved research evidence without importing executable evidence."""

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1] / "exploration"
_AREAS = {"groups", "expenses", "payments", "splits", "settlement"}
_KINDS = ("surprise", "ambiguity", "contradiction", "coverage")
_PRIORITIES = ("normal", "routine")
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"


@dataclass(frozen=True)
class Point:
    """A story's ending, or one attempted action and member in a particular Circle."""

    story_id: str
    group_key: str | None = None
    event: int | None = None
    member_id: int | None = None


@dataclass(frozen=True)
class Finding:
    """The editable record, addressed by a permanent folder number."""

    number: int
    path: Path
    title: str
    priority: str
    areas: tuple[str, ...]
    kind: str
    example: Point
    control: Point | None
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


def _point(path: Path, key: str, value: object) -> Point:
    if not isinstance(value, dict) or not value:
        raise ValueError(f"{path}: {key} needs a story_id.")
    _check_keys(path, value, {"story_id", "group_key", "event", "member_id"})
    for name in ("story_id", "group_key"):
        if name == "group_key" and name not in value:
            continue
        if not isinstance(value.get(name), str) or not value[name].strip():
            raise ValueError(f"{path}: invalid {key}.{name}.")
    if ("event" in value or "member_id" in value or "group_key" in value) and (
        type(value.get("event")) is not int
        or value["event"] < 1
        or type(value.get("member_id")) is not int
    ):
        raise ValueError(f"{path}: {key} needs a positive event and integer member_id.")
    return Point(**value)


def read_finding(folder: Path) -> Finding:
    """Read one finding or staged draft without loading its declarations."""
    match = re.fullmatch(rf"([0-9]{{3,}})-{SLUG}", folder.name)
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
    example = _point(path, "example", fields.get("example"))
    control = _point(path, "control", fields["control"]) if "control" in fields else None
    if control and example.story_id == control.story_id:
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
