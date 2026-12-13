"""Read review memory from Markdown without executing candidate code."""

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
"""Numbered evidence and cross-cutting decision records live under this directory."""


def _document(path: Path) -> tuple[dict[str, object], str]:
    """Read TOML front matter and the first Markdown heading. Leave the prose untouched."""
    text = path.read_text(encoding="utf-8-sig")
    header, separator, body = text.removeprefix("+++\n").partition("\n+++\n")
    if not text.startswith("+++\n") or not separator:
        raise ValueError(f"{path}: expected TOML between +++ lines.")
    try:
        fields = tomllib.loads(header)
    except tomllib.TOMLDecodeError as error:
        raise ValueError(f"{path}: {error}") from error
    heading = body.lstrip().partition("\n")[0]
    if not heading.startswith("# ") or not heading[2:].strip():
        raise ValueError(f"{path}: start the story with a Markdown title.")
    return fields, heading[2:].strip()


def _choice(path: Path, fields: dict[str, object], key: str, choices: tuple[str, ...]) -> str:
    value = fields.get(key)
    if not isinstance(value, str) or value not in choices:
        raise ValueError(f"{path}: {key} must be one of {', '.join(choices)}.")
    return value


def _strings(path: Path, fields: dict[str, object], key: str) -> tuple[str, ...]:
    values = fields.get(key, [])
    if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
        raise ValueError(f"{path}: {key} must be a list of nonempty strings.")
    if len(set(values)) != len(values):
        raise ValueError(f"{path}: duplicate {key}.")
    return tuple(values)


@dataclass(frozen=True)
class Candidate:
    """One member question and the state of its review."""

    folder: Path
    number: int
    title: str
    status: str

    @property
    def queue(self) -> str:
        """Return findings or coverage, based on the evidence directory."""
        return self.folder.parent.name

    @classmethod
    def read(cls, folder: Path) -> Candidate:
        """Use the folder number as the stable ID, even after review."""
        number = int(folder.name.partition("-")[0])
        if number < 1 or not (folder / "cases.py").is_file():
            raise ValueError(f"{folder}: expected a positive number and cases.py.")
        path = folder / "finding.md"
        fields, heading = _document(path)
        status = _choice(path, fields, "status", ("open", "resolved", "dismissed"))
        _strings(path, fields, "areas")
        return cls(folder, number, f"{number:03}  {heading}", status)


def catalog() -> list[Candidate]:
    """List the two queues in shared number order, preserving the original evidence."""
    entries: dict[int, Candidate] = {}
    for queue in ("findings", "coverage"):
        for folder in (ROOT / queue).glob("[0-9]*-*"):
            if not folder.is_dir():
                continue
            item = Candidate.read(folder)
            if item.number in entries:
                raise ValueError(f"Duplicate inbox number {item.number}: {folder.name}")
            entries[item.number] = item
    return [entries[n] for n in sorted(entries)]


@dataclass(frozen=True)
class Decision:
    """A product judgment may apply to several findings and several spec documents."""

    id: str
    title: str
    status: str
    findings: tuple[int, ...]
    folded_into: tuple[str, ...]


def decisions(items: list[Candidate]) -> list[Decision]:
    """Resolve each decision's references in one direction so findings need no backlinks."""
    numbers = {item.number for item in items}
    records: dict[str, Decision] = {}
    for path in sorted((ROOT / "decisions").glob("*.md")):
        if path.name == "README.md":
            continue
        key = path.stem.partition("-")[0]
        if not re.fullmatch(r"D[0-9]{3,}", key) or key in records:
            raise ValueError(f"{path}: expected a unique decision ID like D001.")
        fields, heading = _document(path)
        status = _choice(path, fields, "status", ("accepted", "superseded"))
        _strings(path, fields, "areas")
        refs = fields.get("findings", [])
        if not isinstance(refs, list) or any(type(n) is not int or n not in numbers for n in refs):
            raise ValueError(f"{path}: findings must list existing inbox numbers.")
        if len(set(refs)) != len(refs):
            raise ValueError(f"{path}: duplicate finding reference.")
        targets = _strings(path, fields, "folded_into")
        for target in targets:
            doc = (ROOT.parent / target).resolve()
            if not doc.is_relative_to(ROOT.parent) or not doc.is_file():
                raise ValueError(f"{path}: missing spec document {target}.")
        records[key] = Decision(key, heading, status, tuple(refs), targets)
    return list(records.values())
