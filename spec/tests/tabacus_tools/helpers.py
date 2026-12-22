"""Shared rent stories, finding files and interpretations for tool tests."""

from dataclasses import dataclass
from pathlib import Path
from unittest.mock import patch

from casebook import (
    Scenario,
    Steps,
    expect,
    scenario,
)
from casebook.results import Snapshot
from scenarios.fixtures.maya_and_jo import jo
from scenarios.fixtures.september_rent_60_40 import september_rent_due
from scenarios.splits.test_corrections import (
    case_correct_settled_rent,
    case_correction_stops_at_next_definition,
)
from tabacus_tools import replay, research


@dataclass(frozen=True)
class FixedSnapshot:
    """Supply a recorded state when testing how tools handle altered evidence."""

    snapshot: Snapshot


def rent_record(
    fields: str = "", *, story_id: str = case_correct_settled_rent.id, kind: str = "coverage"
) -> str:
    """Build the Markdown record for a finding about rent."""
    return f"""+++
kind = "{kind}"
example = "{story_id}"
{fields}
+++

# Rent

Jo’s payment still counts
after the correction.
"""


def rent_folder(folder: Path, fields: str = "", *, kind: str = "coverage") -> Path:
    """Write a finding and its runnable rent story to the supplied folder."""
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "finding.md").write_text(rent_record(fields, kind=kind), encoding="utf-8")
    (folder / "cases.py").write_text(
        "from scenarios.splits.test_corrections import case_correct_settled_rent\n",
        encoding="utf-8",
    )
    return folder


def verify_story(inbox: Path, story: Scenario) -> research.Verification:
    """Verify a single story in a temporary finding, including both executions."""
    folder = rent_folder(inbox / "example")
    (folder / "finding.md").write_text(rent_record(story_id=story.id), encoding="utf8")
    with patch.object(replay, "_scenarios_in", return_value=[story]):
        return research.finding("example").verify()


def verify_rent_pair(inbox: Path) -> research.Verification:
    """Declare the control first so a viewer must follow the verified review order."""
    control = case_correction_stops_at_next_definition
    rent_folder(inbox / "rent", f'control = "{control.id}"')
    with patch.object(replay, "_scenarios_in", return_value=[control, case_correct_settled_rent]):
        return research.finding("rent").verify()


@scenario(id="rent.unpaid", start=september_rent_due)
def unpaid_rent() -> Steps:
    """Jo still owes rent."""
    yield expect(jo.is_settled())


PAINT_NOTE = "The paint charge fell from $20 to $12. The Studio receipt stays at $50."
