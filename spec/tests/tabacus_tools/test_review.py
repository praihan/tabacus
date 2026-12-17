"""Selecting and presenting original evidence from verified findings."""

from dataclasses import asdict, replace
from pathlib import Path
from unittest.mock import patch

import pytest

from casebook.execution import run
from scenarios.splits.test_corrections import (
    case_correct_settled_rent,
    case_correction_stops_at_next_definition,
)
from tabacus_tools import replay, research, viewer

from .helpers import PAINT_NOTE, rent_folder, rent_record, unpaid_rent, verify_story, viewer_payload


def test_moved_finding_can_replay_verify_and_render_without_an_inbox(inbox: Path) -> None:
    moved = rent_folder(inbox.parent / "elsewhere" / "rent")
    with patch.object(Path, "glob", side_effect=AssertionError("read other findings")):
        item = research.read_finding(moved)
        checked = item.verify()
        assert checked.finding is item
        assert checked.runs == (run(case_correct_settled_rent),)
        assert checked.issues == checked.blockers == checked.failures == ()
        assert checked.for_review() == research.ReviewCases(checked.runs[0])
        fragment = viewer.render_finding(checked, example_note=PAINT_NOTE)
        assert viewer_payload(fragment)["source"] == "finding/rent"


def test_review_keeps_the_original_evidence_after_edits(inbox: Path) -> None:
    folder = rent_folder(inbox / "rent")
    checked = research.finding("rent").verify()
    (original,) = checked.runs
    checked.finding.cases.write_text("invalid python", encoding="utf8")
    (folder / "finding.md").write_text(rent_record().replace("# Rent", "# New"), encoding="utf8")

    selection = checked.for_review()
    assert isinstance(selection, research.ReviewCases) and selection.example is original
    assert selection.control is None and selection.runs == (original,)
    fragment = viewer.render_finding(checked, example_note=PAINT_NOTE)
    assert viewer_payload(fragment)["title"] == "Rent"

    broken = research.finding("rent").verify()
    assert broken.finding.title == "New"
    assert broken.runs == () and not broken.failures
    assert broken.blockers == broken.issues
    with pytest.raises(ValueError, match="SyntaxError"):
        broken.for_review()
    with pytest.raises(ValueError, match="SyntaxError"):
        viewer.render_finding(broken)


def test_review_links_the_example_and_control_with_or_without_notes(inbox: Path) -> None:
    first, second = case_correct_settled_rent, case_correction_stops_at_next_definition
    rent_folder(inbox / "rent", f'control = "{second.id}"')
    with patch.object(replay, "_scenarios_in", return_value=[second, first]):
        checked = research.finding("rent").verify()
    assert [run.story_id for run in checked.runs] == [second.id, first.id]
    selected = checked.for_review()
    assert selected == research.ReviewCases(example=checked.runs[1], control=checked.runs[0])
    assert selected.runs == (checked.runs[1], checked.runs[0])
    example = viewer.Interpretation(
        question="Why does Jo owe another $100?",
        explanation="Her share rose to $500 and her $400 payment still counts.",
        takeaway="The correction reopened September.",
    )
    control = viewer.Interpretation(
        question="Why does Jo owe $850?",
        explanation="The $100 for September adds to the $750 due for October.",
        takeaway="October keeps its own agreement.",
    )
    for a, b in ((None, None), (example, None), (None, control), (example, control)):
        fragment = viewer.render_finding(checked, example_note=a, control_note=b)
        left, right = viewer_payload(fragment)["stories"]
        assert (left["label"], right["label"]) == ("Example", "Control")
        assert (left["story_id"], right["story_id"]) == (first.id, second.id)
        for story, target, note in ((left, right, a), (right, left, b)):
            assert story["focus"]["interpretation"] == (asdict(note) if note else None)
            assert story["focus"]["compare_to"] == target["case_id"]


def test_single_example_has_no_control_or_link(inbox: Path) -> None:
    checked = verify_story(inbox, case_correct_settled_rent)
    fragment = viewer.render_finding(checked)
    (story,) = viewer_payload(fragment)["stories"]
    assert story["label"] == "Example" and story["focus"]["compare_to"] is None
    assert story["focus"]["interpretation"] is None
    with pytest.raises(ValueError, match="has no control"):
        viewer.render_finding(checked, example_note=PAINT_NOTE, control_note=PAINT_NOTE)


def test_completion_keeps_a_reproducible_failed_expectation_for_review(inbox: Path) -> None:
    folder = rent_folder(research.start("rent"))
    (folder / "cases.py").write_text(
        f'''from casebook import Steps, expect, scenario
from scenarios.fixtures.maya_and_jo import jo
from scenarios.fixtures.september_rent_60_40 import september_rent_due
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint

@scenario(id="{case_correct_settled_rent.id}", start=september_rent_due)
def case_unpaid() -> Steps:
    """Is Jo settled?"""
    yield expect(jo.is_settled())
''',
        encoding="utf8",
    )
    checked = research.complete(folder)
    passing, failed = checked.runs
    assert passing.passed and not failed.passed
    assert checked.for_review() == research.FailedCases((failed,))
    assert checked.blockers == ()
    (failure,) = checked.failures
    assert failure.name == checked.finding.name == "rent"
    assert failure.kind == "failure" and "400" in failure.message
    assert checked.issues == (failure,)
    assert research.verify_all() == [failure]
    payload = viewer_payload(viewer.render_finding(checked))
    assert payload == viewer_payload(viewer.render_finding(checked, example_note=PAINT_NOTE))
    draft = viewer.Chapter(passing, title="Payment", narration="A passing variation.")
    story = viewer.Narrative(chapters=(draft,))
    assert payload == viewer_payload(viewer.render_finding(checked, narrative=story))
    assert "narrative" not in viewer_payload(viewer.render(passing, failed, narrative=story))
    (story,) = payload["stories"]
    assert payload["source"] == "finding/rent"
    assert not story["passed"] and story["story_id"] == failed.story_id
    assert story["focus"] is None


def test_review_keeps_all_failed_stories_in_declaration_order(inbox: Path) -> None:
    item = research.read_finding(rent_folder(inbox / "rent"))
    stories = [unpaid_rent, case_correct_settled_rent, replace(unpaid_rent, id="rent.again")]
    with patch.object(replay, "_scenarios_in", return_value=stories):
        checked = item.verify()
    selected = checked.for_review()
    assert isinstance(selected, research.FailedCases)
    first, last = selected.runs
    assert first is checked.runs[0] and last is checked.runs[2]
    data = viewer_payload(viewer.render_finding(checked))
    assert [story["story_id"] for story in data["stories"]] == [first.story_id, last.story_id]


def test_name_and_viewer_source_survive_completion(inbox: Path) -> None:
    folder = rent_folder(research.start("rent-correction"))
    item = research.read_finding(folder)
    assert item.name == "rent-correction" and item.title == "Rent"
    checked = item.verify()
    assert not checked.issues
    (selected,) = checked.for_review().runs
    assert selected is checked.runs[0] and selected.story_id == item.example
    fragment = viewer.render_finding(checked, example_note=PAINT_NOTE)
    assert viewer_payload(fragment)["source"] == "finding/rent-correction"

    completed = research.complete(folder)
    assert completed.finding == research.finding(item.name)
    assert completed.finding.path == inbox / item.name / "finding.md"
    assert not folder.exists() and not research.unfinished()
    completed_fragment = viewer.render_finding(completed, example_note=PAINT_NOTE)
    assert viewer_payload(completed_fragment) == viewer_payload(fragment)


def test_shared_story_ids_work_across_findings_and_compare_without_collisions(inbox: Path) -> None:
    rent_folder(inbox / "rent")
    with patch.object(replay, "run", wraps=run) as execute:
        checked = research.complete(rent_folder(research.start("other")))
        assert execute.call_count == 2
    assert not research.verify_all()
    first = research.finding("rent").verify()
    shared_id = first.finding.example
    assert shared_id == checked.finding.example
    (left,) = first.for_review().runs
    (right,) = checked.for_review().runs
    assert left is first.runs[0] and right is checked.runs[0]
    assert left == right and left is not right
    left_case = viewer.Case(left, label="First", interpretation=PAINT_NOTE, compare_to=right)
    right_case = viewer.Case(right, label="Second", interpretation=PAINT_NOTE, compare_to=left)
    fragment = viewer.render(left_case, right_case)
    a, b = viewer_payload(fragment)["stories"]
    assert a["story_id"] == b["story_id"] == left.story_id == right.story_id == shared_id
    assert a["case_id"] != b["case_id"]
    assert a["focus"]["compare_to"] == b["case_id"]
    assert b["focus"]["compare_to"] == a["case_id"]
    assert a["steps"][-1]["location"]["story_id"] == shared_id
    assert viewer_payload(viewer.render(right_case, left_case))["stories"] == [b, a]

    # Even identical labels and story IDs must leave a reachable comparison target.
    same_label = replace(right_case, label=left_case.label)
    one, two = viewer_payload(viewer.render(left_case, same_label))["stories"]
    assert one["case_id"] != two["case_id"]
    assert one["focus"]["compare_to"] == two["case_id"]

    # A fresh pair of equal results produces the same presentation identifiers.
    again_left, again_right = run(case_correct_settled_rent), run(case_correct_settled_rent)
    assert (
        viewer.render(
            replace(left_case, run=again_left, compare_to=again_right),
            replace(right_case, run=again_right, compare_to=again_left),
        )
        == fragment
    )
