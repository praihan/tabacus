"""Store research findings as self-contained directories.

    exploration/findings/
    ├── scheduled-payment/
    │   ├── finding.md     Observation and metadata
    │   ├── cases.py       Executable Casebook stories
    │   └── notes.md       Optional investigation history
    └── WIP-rent/
        └── ...

The filesystem is the source of truth. Each finding can be moved
or removed independently.

read_record() extracts the TOML metadata, title and opening paragraph
from finding.md so research.brief() can summarize findings without
executing their stories.

                 complete()
    WIP-rent/ ───────────────► rent/
              ◄───────────────
                  reopen()

start() creates or resumes unfinished work. Collection-wide checks
skip WIP folders. Only one of the two locations may exist at a time.

research.py verifies the evidence before complete() removes the prefix.
"""

import re
import tomllib
from pathlib import Path

WIP = "WIP-"
_ALLOWED_FILES = ("finding.md", "cases.py", "notes.md")


def _validate_name(name: str) -> None:
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", name):
        raise ValueError(f"Invalid finding name {name!r}. Use lowercase words joined by hyphens.")
    if name.startswith(WIP.lower()):
        raise ValueError(f"Invalid finding name {name!r}. The wip- prefix is reserved.")


def _check_folder(folder: Path) -> None:
    if folder.is_symlink() or folder.is_junction() or not folder.is_dir():
        raise ValueError(f"{folder}: expected a local finding directory.")


def _read_header(path: Path) -> tuple[dict[str, object], str]:
    """Parse the TOML between +++ lines and return it with the remaining Markdown."""
    text = path.read_text(encoding="utf-8-sig")
    opening, _, rest = text.partition("\n")
    header, closing, body = rest.partition("\n+++\n")
    if opening != "+++" or not closing:
        raise ValueError(f"{path}: expected TOML between +++ lines.")

    try:
        return tomllib.loads(header), body
    except tomllib.TOMLDecodeError as error:
        raise ValueError(f"{path}: {error}") from error


def _title_and_summary(path: Path, body: str) -> tuple[str, str]:
    """Use the first heading and the paragraph below it for the research brief."""
    heading, _, contents = body.strip().partition("\n")
    marker, _, title = heading.partition(" ")
    title = title.strip()
    if marker != "#" or not title:
        raise ValueError(f"{path}: expected a title starting with '# '.")

    words = []
    for line in contents.lstrip().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            break
        words.extend(line.split())
    if not words:
        raise ValueError(f"{path}: expected an opening summary below the title.")
    return title, " ".join(words)


def read_record(path: Path) -> tuple[dict[str, object], str, str]:
    """Read a finding's TOML fields, title and summary without executing its stories."""
    folder = path.parent
    _check_folder(folder)
    _validate_name(folder.name.removeprefix(WIP))
    if not path.is_file() or not (folder / "cases.py").is_file():
        raise ValueError(f"{folder}: expected finding.md and cases.py.")

    fields, body = _read_header(path)
    title, summary = _title_and_summary(path, body)
    return fields, title, summary


def _paths(root: Path, name: str, *, expect_completed: bool) -> tuple[Path, Path]:
    """Return the completed and WIP paths, rejecting conflicting folders.

    Lookup and reopening require the completed path to exist. Starting
    and completing work require that path to be free.
    """
    _validate_name(name)
    completed = root / "findings" / name
    working = completed.with_name(WIP + name)
    has_completed = completed.exists(follow_symlinks=False)
    has_working = working.exists(follow_symlinks=False)

    if has_completed and has_working:
        raise ValueError(f"Conflicting finding folders: {completed} and {working}.")
    if has_completed and not expect_completed:
        raise ValueError(f"Finding {name!r} already exists. Use research.reopen({name!r}).")
    if expect_completed and not has_completed:
        if has_working:
            raise ValueError(f"Finding {name!r} is in progress at {working}.")
        raise ValueError(f"Unknown finding {name!r}.")
    return completed, working


def completed_names(root: Path) -> list[str]:
    """List completed names alphabetically, including malformed entries for verification."""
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
    """Require a completed finding with no conflicting WIP folder."""
    completed, _ = _paths(root, name, expect_completed=True)
    return completed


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
    completed, working = _paths(root, name, expect_completed=True)
    _check_folder(completed)
    return completed.rename(working)


def prepare_completion(root: Path, folder: Path) -> Path:
    """Validate the WIP location and reject links or unexpected files before verification."""
    if folder.parent.resolve() != root / "findings" or not folder.name.startswith(WIP):
        raise ValueError("Complete a WIP folder returned by research.start() or research.reopen().")
    name = folder.name.removeprefix(WIP)
    _, working = _paths(root, name, expect_completed=False)
    _check_folder(working)
    for path in working.iterdir():
        if path.name not in _ALLOWED_FILES or path.is_symlink() or not path.is_file():
            raise ValueError(f"Unexpected file in finding: {path}")
    return working


def complete(folder: Path) -> Path:
    """Remove the WIP prefix from a verified folder and return its new path."""
    name = folder.name.removeprefix(WIP)
    return folder.rename(folder.with_name(name))
