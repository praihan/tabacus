"""Check research records without importing or running candidate scenarios."""

import re
import tomllib
from collections.abc import Collection
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1] / "exploration"
_FINDING_STATUSES = ("open", "resolved", "dismissed")
_FINDING_PRIORITIES = ("normal", "routine")
_DECISION_STATUSES = ("accepted", "superseded")


def _read_metadata(path: Path, statuses: tuple[str, ...]) -> dict[str, object]:
    """Read the TOML header and check the title and fields shared by both record formats."""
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
    if fields.get("status") not in statuses:
        raise ValueError(f"{path}: status must be one of {', '.join(statuses)}.")
    _string_list(path, fields, "areas")
    return fields


def _string_list(path: Path, fields: dict[str, object], key: str) -> list[str]:
    """An omitted list is empty. Entries must be distinct and contain visible text."""
    values = fields.get(key, [])
    if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
        raise ValueError(f"{path}: {key} must be a list of nonempty strings.")
    if len(set(values)) != len(values):
        raise ValueError(f"{path}: duplicate {key}.")
    return values


def case_files(*, open_only: bool = False, priority: str | None = None) -> dict[int, Path]:
    """Return finding case files in number order without executing them.

    An omitted priority in a finding means normal. An unfiltered lookup
    includes both priorities. Check every record even when filtering so
    closed and routine findings still reserve their numbers.
    """
    if priority is not None and priority not in _FINDING_PRIORITIES:
        raise ValueError(f"priority must be one of {', '.join(_FINDING_PRIORITIES)}.")

    files: dict[int, Path] = {}
    for folder in sorted((_ROOT / "findings").glob("[0-9]*-*")):
        if not folder.is_dir():
            continue
        number = int(folder.name.partition("-")[0])
        path = folder / "cases.py"
        if number < 1 or not path.is_file():
            raise ValueError(f"{folder}: expected a positive number and cases.py.")
        if number in files:
            raise ValueError(f"Duplicate inbox number {number}: {folder.name}")
        files[number] = path

    selected: dict[int, Path] = {}
    for number, path in sorted(files.items()):
        record = path.with_name("finding.md")
        fields = _read_metadata(record, _FINDING_STATUSES)
        level = fields.get("priority", "normal")
        if level not in _FINDING_PRIORITIES:
            raise ValueError(f"{record}: priority must be one of {', '.join(_FINDING_PRIORITIES)}.")
        if open_only and fields["status"] != "open":
            continue
        if priority is None or level == priority:
            selected[number] = path
    return selected


def _validate_decision(path: Path, numbers: Collection[int]) -> None:
    """Check references to numbered evidence and to documents inside the spec directory."""
    fields = _read_metadata(path, _DECISION_STATUSES)
    refs = fields.get("findings", [])
    if not isinstance(refs, list) or any(type(n) is not int or n not in numbers for n in refs):
        raise ValueError(f"{path}: findings must list existing inbox numbers.")
    if len(set(refs)) != len(refs):
        raise ValueError(f"{path}: duplicate finding reference.")

    for target in _string_list(path, fields, "folded_into"):
        doc = (_ROOT.parent / target).resolve()
        if not doc.is_relative_to(_ROOT.parent) or not doc.is_file():
            raise ValueError(f"{path}: missing spec document {target}.")


def validate_records() -> None:
    """Check findings, decision IDs and links without loading cases.py."""
    files = case_files()
    seen: set[str] = set()
    for path in sorted((_ROOT / "decisions").glob("*.md")):
        if path.name == "README.md":
            continue
        key = path.stem.partition("-")[0]
        if not re.fullmatch(r"D[0-9]{3,}", key) or key in seen:
            raise ValueError(f"{path}: expected a unique decision ID like D001.")
        seen.add(key)
        _validate_decision(path, files)
