"""Read finding records and manage their folders without executing Casebook stories."""

import re
import tomllib
from pathlib import Path

WIP = "WIP-"
_FILES = ("finding.md", "cases.py", "notes.md")


def _validate_name(name: str) -> None:
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", name):
        raise ValueError(f"Invalid finding name {name!r}. Use lowercase words joined by hyphens.")
    if name.startswith(WIP.lower()):
        raise ValueError(f"Invalid finding name {name!r}. The wip- prefix is reserved.")


def _check_folder(folder: Path) -> None:
    if folder.is_symlink() or folder.is_junction() or not folder.is_dir():
        raise ValueError(f"{folder}: expected a local finding directory.")


def read_record(path: Path) -> tuple[dict[str, object], str, str]:
    """Read a finding's TOML fields, title and summary. Leave the body and cases untouched."""
    folder = path.parent
    _check_folder(folder)
    _validate_name(folder.name.removeprefix(WIP))
    if not path.is_file() or not (folder / "cases.py").is_file():
        raise ValueError(f"{folder}: expected finding.md and cases.py.")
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


def _paths(root: Path, name: str, *, expect_completed: bool) -> tuple[Path, Path]:
    """Resolve the ready and WIP paths. Only reads and reopening require a completed finding."""
    _validate_name(name)
    ready = root / "findings" / name
    working = ready.with_name(WIP + name)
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


def completed_names(root: Path) -> list[str]:
    """List names in review order, retaining malformed entries for verification."""
    return sorted(
        path.name
        for path in (root / "findings").glob("*")
        if path.name != "__pycache__" and not path.name.startswith(WIP)
    )


def unfinished(root: Path) -> list[Path]:
    """List WIP directories in name order without requiring complete records."""
    return sorted(
        folder
        for folder in (root / "findings").glob(f"{WIP}*", case_sensitive=True)
        if folder.is_dir()
    )


def completed_folder(root: Path, name: str) -> Path:
    """Resolve one completed finding and reject conflicting or incomplete folders."""
    ready, _ = _paths(root, name, expect_completed=True)
    return ready


def start(root: Path, name: str) -> Path:
    """Create or resume a WIP folder. Leave completed findings in place."""
    _, working = _paths(root, name, expect_completed=False)
    if working.exists(follow_symlinks=False):
        _check_folder(working)
    else:
        working.mkdir(parents=True)
    return working


def reopen(root: Path, name: str) -> Path:
    """Rename an existing completed folder to its WIP name."""
    ready, working = _paths(root, name, expect_completed=True)
    _check_folder(ready)
    return ready.rename(working)


def completion_paths(root: Path, folder: Path) -> tuple[Path, Path]:
    """Require a local WIP folder and return its source and unused destination."""
    if folder.parent.resolve() != root / "findings" or not folder.name.startswith(WIP):
        raise ValueError("Complete a WIP folder returned by research.start() or research.reopen().")
    destination, folder = _paths(root, folder.name.removeprefix(WIP), expect_completed=False)
    return folder, destination


def check_contents(folder: Path) -> None:
    """Allow only regular finding files before running stories for completion."""
    for path in folder.iterdir():
        if path.name not in _FILES or path.is_symlink() or not path.is_file():
            raise ValueError(f"Unexpected file in finding: {path}")
