"""Contracts between the local tools and Casebook's structured results."""

import json
from html import unescape
from pathlib import Path
from unittest.mock import patch

import pytest

from casebook import Steps, expect, scenario
from casebook.execution import run
from scenarios.fixtures.maya_and_jo import jo
from scenarios.fixtures.september_rent_60_40 import september_rent_due
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint
from scenarios.splits.test_corrections import (
    case_correct_settled_rent,
    case_correction_stops_at_next_definition,
)
from tabacus_tools import catalog, research, viewer


def test_record_checks_and_open_replays_skip_closed_code(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(research, "_ROOT", tmp_path)
    closed = tmp_path / "findings" / "001-rent"
    closed.mkdir(parents=True)
    (closed / "finding.md").write_text(
        '+++\nstatus = "resolved"\npriority = "routine"\n+++\n# Rent\n', encoding="utf-8"
    )
    cases = closed / "cases.py"
    cases.write_text('raise AssertionError("Executed closed evidence")', encoding="utf-8")

    decision = tmp_path / "decisions" / "D001-rent.md"
    decision.parent.mkdir()
    decision.write_text(
        '+++\nstatus = "accepted"\nfindings = [1]\n+++\n# Keep the rent split\n',
        encoding="utf-8",
    )
    research.validate_records()
    assert not research.case_files(open_only=True, priority="routine")
    assert not catalog.run_open()

    cases.write_text(
        "from scenarios.splits.test_corrections import case_correct_settled_rent\n",
        encoding="utf-8",
    )
    assert catalog.run_finding(1) == [run(case_correct_settled_rent)]


def test_changing_priority_preserves_the_finding_and_open_replay(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(research, "_ROOT", tmp_path)
    folder = tmp_path / "findings" / "004-rent"
    folder.mkdir(parents=True)
    cases = folder / "cases.py"
    cases.write_text(
        "from scenarios.splits.test_corrections import case_correct_settled_rent\n",
        encoding="utf-8",
    )
    record = folder / "finding.md"
    record.write_text('+++\nstatus = "open"\n+++\n# Rent\n', encoding="utf-8")
    assert research.case_files(priority="normal") == {4: cases}
    assert not research.case_files(priority="routine")

    record.write_text('+++\nstatus = "open"\npriority = "routine"\n+++\n# Rent\n', encoding="utf-8")
    assert research.case_files(open_only=True, priority="routine") == {4: cases}
    assert not research.case_files(priority="normal")
    assert catalog.run_open() == catalog.run_finding(4) == [run(case_correct_settled_rent)]


def test_filtered_lookup_still_checks_priority_on_closed_findings(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(research, "_ROOT", tmp_path)
    folder = tmp_path / "findings" / "003-rent"
    folder.mkdir(parents=True)
    (folder / "cases.py").touch()
    (folder / "finding.md").write_text(
        '+++\nstatus = "resolved"\npriority = "rotuine"\n+++\n# Rent\n', encoding="utf-8"
    )
    with pytest.raises(ValueError, match="finding.md: priority"):
        research.case_files(open_only=True, priority="normal")


def test_accepted_comparison_follows_requested_order() -> None:
    first, second = case_correction_stops_at_next_definition, case_correct_settled_rent
    assert catalog.run_scenarios(first.id, second.id) == [run(first), run(second)]


def test_invalid_selection_fails_before_any_scenario_runs() -> None:
    known = case_correct_settled_rent.id
    with patch.object(catalog, "run") as execute:
        with pytest.raises(ValueError, match="Unknown"):
            catalog.run_scenarios(known, "unknown.id")
        with pytest.raises(ValueError, match="distinct"):
            catalog.run_scenarios(known, known)
        execute.assert_not_called()


def test_render_preserves_a_failed_check_and_keeps_the_title_inert() -> None:
    @scenario(id="test.unpaid", start=september_rent_due)
    def unpaid() -> Steps:
        """Is Jo settled?"""
        yield expect(jo).is_settled()

    result = run(unpaid)
    title = "Rent </template> & <!-- evidence -->"
    fragment = viewer.render([result], title=title)
    assert title not in fragment
    data = fragment.split('<template id="evidence">', 1)[1].split("</template>", 1)[0]
    payload = json.loads(unescape(data))
    assert payload["title"] == title
    assert payload["focus"] == {}
    (story,) = payload["stories"]
    assert not story["passed"]
    failed = story["steps"][-1]
    assert failed["before"] == failed["after"]
    snapshot = story["states"][failed["after"]]
    assert snapshot["balances"][str(jo.id)] == -40_000
    assert failed["observation"] == {"kind": "Comparison", "expected": 0, "actual": -40_000}


def test_focus_counts_only_actions_in_the_selected_circle() -> None:
    result = run(case_two_receipts_named_paint)
    home = viewer.Focus(group_key="home", member_id=jo.id, event=2)
    studio = viewer.Focus(group_key="studio", member_id=jo.id, event=2)

    viewer.render([result], focus={result.story_id: home})
    with pytest.raises(ValueError, match="no event 2"):
        viewer.render([result], focus={result.story_id: studio})
