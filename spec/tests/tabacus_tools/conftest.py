"""Isolate each test that works with a collection of findings."""

from pathlib import Path

import pytest

from tabacus_tools import research


@pytest.fixture
def inbox(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Redirect research operations to a fresh temporary collection."""
    monkeypatch.setattr(research, "ROOT", tmp_path)
    return tmp_path / "findings"
