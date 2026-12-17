"""Shared rent stories, finding files and viewer evidence for tool tests."""

import json
from html import unescape
from pathlib import Path
from typing import Any
from unittest.mock import patch

from casebook import (
    Scenario,
    Steps,
    expect,
    scenario,
)
from scenarios.fixtures.maya_and_jo import jo
from scenarios.fixtures.september_rent_60_40 import september_rent_due
from scenarios.splits.test_corrections import (
    case_correct_settled_rent,
)
from tabacus_tools import replay, research, viewer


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


@scenario(id="rent.unpaid", start=september_rent_due)
def unpaid_rent() -> Steps:
    """Jo still owes rent."""
    yield expect(jo.is_settled())


PAINT_NOTE = viewer.Interpretation(
    question="Why does Jo owe less at Home?",
    explanation="The paint charge fell from $20 to $12.",
    takeaway="The Studio receipt has the same name and stays at $50.",
)


def viewer_payload(fragment: str) -> dict[str, Any]:
    """Read the recorded evidence embedded in a rendered walkthrough."""
    data = fragment.split('<template id="evidence">', 1)[1].split("</template>", 1)[0]
    return json.loads(unescape(data))
