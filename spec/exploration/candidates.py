"""Check the structure of research records without executing candidate code."""

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
"""Numbered evidence and cross-cutting decision records live under this directory."""


def _document(path: Path, statuses: tuple[str, ...]) -> dict[str, object]:
    """Validate the shared Markdown header and leave all editorial judgments to the agent."""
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
    status = fields.get("status")
    if not isinstance(status, str) or status not in statuses:
        raise ValueError(f"{path}: status must be one of {', '.join(statuses)}.")
    _strings(path, fields, "areas")
    return fields


def _strings(path: Path, fields: dict[str, object], key: str) -> tuple[str, ...]:
    values = fields.get(key, [])
    if not isinstance(values, list) or any(not isinstance(v, str) or not v.strip() for v in values):
        raise ValueError(f"{path}: {key} must be a list of nonempty strings.")
    if len(set(values)) != len(values):
        raise ValueError(f"{path}: duplicate {key}.")
    return tuple(values)


def case_files(*, open_only: bool = False) -> dict[int, Path]:
    """Index the two queues by number. Closed items still reserve their numbers."""
    files: dict[int, Path] = {}
    for queue in ("findings", "coverage"):
        for folder in sorted((ROOT / queue).glob("[0-9]*-*")):
            if not folder.is_dir():
                continue
            number = int(folder.name.partition("-")[0])
            if number < 1 or not (folder / "cases.py").is_file():
                raise ValueError(f"{folder}: expected a positive number and cases.py.")
            if number in files:
                raise ValueError(f"Duplicate inbox number {number}: {folder.name}")
            files[number] = folder / "cases.py"

    selected: dict[int, Path] = {}
    for number, file in sorted(files.items()):
        fields = _document(file.with_name("finding.md"), ("open", "resolved", "dismissed"))
        if not open_only or fields["status"] == "open":
            selected[number] = file
    return selected


def validate_records() -> None:
    """Check both queues and decision links, including links to archived evidence."""
    numbers = case_files().keys()
    seen: set[str] = set()
    for path in sorted((ROOT / "decisions").glob("*.md")):
        if path.name == "README.md":
            continue
        key = path.stem.partition("-")[0]
        if not re.fullmatch(r"D[0-9]{3,}", key) or key in seen:
            raise ValueError(f"{path}: expected a unique decision ID like D001.")
        seen.add(key)
        fields = _document(path, ("accepted", "superseded"))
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
