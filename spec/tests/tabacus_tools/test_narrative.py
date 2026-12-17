"""Chapter and receipt destinations within recorded walkthroughs."""

from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import pytest

from casebook import member
from casebook.execution import run
from casebook.results import Rejected
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint
from scenarios.settlement.test_plans import case_half_payment_changes_both_recipients
from scenarios.splits.test_corrections import (
    case_correct_settled_rent,
    case_correction_stops_at_next_definition,
    case_rejected_edit_preserves_settlement,
)
from tabacus_tools import replay, research, viewer

from .helpers import PAINT_NOTE, rent_folder, viewer_payload


def test_chapters_use_the_verified_replay_without_changing_either_focus(inbox: Path) -> None:
    first, second = case_correct_settled_rent, case_correction_stops_at_next_definition
    rent_folder(inbox / "rent", f'control = "{second.id}"')
    with patch.object(replay, "_scenarios_in", return_value=[second, first]):
        checked = research.finding("rent").verify()
    selected = checked.for_review()
    assert isinstance(selected, research.ReviewCases) and selected.control is not None
    example, control = selected.example, selected.control
    payment = next(step for step in example.attempts if step.after.payments)
    chapter = viewer.Chapter(
        run=example,
        title="September",
        narration="Jo pays Maya.",
        at=viewer.Focus(step=payment, member=maya),
        visual="payments",
    )
    receipt = viewer.Receipt(expense="september-rent", reference=control)
    story = viewer.Narrative(
        headline="Rent </template> & <!-- chapters -->",
        chapters=(chapter, replace(chapter, at=None, title="Correction", visual=receipt)),
        comparison=replace(chapter, at=None, run=control, title="October"),
    )
    note = viewer.Interpretation(
        question="Why $100 more?", explanation="Jo’s share rose.", takeaway="Her payment stands."
    )
    plain = viewer.render_finding(checked, example=note, control=note)
    with patch.object(replay, "run_file", side_effect=AssertionError("unexpected execution")):
        page = viewer.render_finding(checked, example=note, control=note, narrative=story)
    assert "function mountChapters" not in plain
    assert story.headline and story.headline not in page
    data = viewer_payload(page)
    narrative = data.pop("narrative")
    assert narrative["headline"] == story.headline
    assert data == viewer_payload(plain)
    left, right = data["stories"]
    paid, corrected, contrast = narrative["pages"]
    assert paid["at"]["story"] == corrected["at"]["story"] == left["case_id"]
    assert paid["at"]["position"] == 3
    assert paid["at"]["member"] == {"id": str(maya.id), "name": maya.name}
    assert paid["visual"] == "payments" and "reference" not in paid
    assert corrected["visual"] == "receipt" and corrected["expense"] == "september-rent"
    assert corrected["reference"] == contrast["at"]
    assert corrected["at"]["position"] == left["focus"]["event"] == 4
    assert corrected["at"]["member"]["name"] == jo.name
    assert contrast["at"]["story"] == left["focus"]["compare_to"] == right["case_id"]
    assert contrast["at"]["position"] == right["focus"]["event"] == 6
    assert "run" not in paid and "step" not in paid["at"]


def test_plan_change_uses_the_attempt_that_switches_another_members_recipient() -> None:
    result = run(case_half_payment_changes_both_recipients)
    installment = next(step for step in result.attempts if "half" in step.after.payments)
    ana = installment.before.suggestions[0].sender
    assert installment.before.balances[ana] == installment.after.balances[ana]
    chapter = viewer.Chapter(
        run=result,
        at=viewer.Focus(step=installment, member=ana),
        title="Ana still owes $10",
        narration="Bo paid half. Ana's suggested recipient changed.",
        visual="plan-change",
    )
    data = viewer_payload(viewer.render(result, narrative=viewer.Narrative(chapters=(chapter,))))
    (page,) = data.pop("narrative")["pages"]
    assert data == viewer_payload(viewer.render(result))
    assert page["visual"] == "plan-change"
    assert page["at"]["member"]["name"] == "Ana"
    (story,) = data["stories"]
    assert story["focus"] is None
    attempts = [step for step in story["steps"] if step["observation"]["kind"] != "Comparison"]
    payment = attempts[page["at"]["position"] - 1]
    before, after = (story["states"][payment[key]] for key in ("before", "after"))
    assert before["suggestions"][0]["recipient"]["name"] == "Dev"
    assert after["suggestions"][0]["recipient"]["name"] == "Cy"
    assert list(after["payments"]) == ["half"]


def test_chapters_require_the_selected_execution_and_a_real_attempt() -> None:
    first = run(case_two_receipts_named_paint)
    second = run(case_two_receipts_named_paint)
    assert first == second and first is not second
    home = viewer.Focus(step=first.attempts[2], member=jo)
    chapter = viewer.Chapter(run=first, at=home, title="Home", narration="The price fell.")
    story = viewer.Narrative(chapters=(chapter,))
    with patch("tabacus_tools.viewer._render.capture", side_effect=AssertionError("captured")):
        with pytest.raises(ValueError, match="run in this walkthrough"):
            viewer.render(second, narrative=story)
        with pytest.raises(ValueError, match="this execution"):
            viewer.render(
                second, narrative=replace(story, chapters=(replace(chapter, run=second),))
            )
        with pytest.raises(ValueError, match="no focus"):
            viewer.render(first, narrative=replace(story, chapters=(replace(chapter, at=None),)))
        with pytest.raises(ValueError, match="at least one chapter"):
            viewer.Narrative(chapters=())

    studio = viewer.Focus(step=second.attempts[1], member=maya)
    contrast = replace(chapter, run=second, at=studio, title="Studio")
    page = viewer.render(
        viewer.Case(second, label="Other"),
        viewer.Case(first, label="Original"),
        narrative=replace(story, comparison=contrast),
    )
    data = viewer_payload(page)
    other, original = data["stories"]
    a, b = (p["at"] for p in data["narrative"]["pages"])
    assert a["story"] == original["case_id"] != other["case_id"] == b["story"]
    assert (a["group"], a["circle"], a["position"]) == ("home", "Home", 2)
    assert (b["group"], b["circle"], b["position"]) == ("studio", "Studio", 1)


def test_receipt_tracks_a_specific_run_and_circle_across_menu_orders() -> None:
    first = run(case_two_receipts_named_paint)
    second = run(case_two_receipts_named_paint)
    original = viewer.Case(first, label="Original")
    corrected = viewer.Case(second, label="Corrected")
    receipt = viewer.Receipt(
        expense="paint", reference=second, at=viewer.Focus(step=second.attempts[2], member=jo)
    )
    chapter = viewer.Chapter(
        run=first,
        at=viewer.Focus(step=first.attempts[0], member=maya),
        title="Home",
        narration="Maya entered the higher price.",
        visual=receipt,
    )
    story = viewer.Narrative(chapters=(chapter,))
    for cases in ((original, corrected), (corrected, original)):
        data = viewer_payload(viewer.render(*cases, narrative=story))
        (page,) = data["narrative"]["pages"]
        ids = {case["label"]: case["case_id"] for case in data["stories"]}
        assert page["at"]["story"] == ids["Original"] != ids["Corrected"]
        assert page["at"]["position"] == 1
        assert page["reference"] == {
            "story": ids["Corrected"],
            "group": "home",
            "circle": "Home",
            "position": 2,
            "member": {"id": str(jo.id), "name": jo.name},
        }

    with patch("tabacus_tools.viewer._render.capture", side_effect=AssertionError("captured")):
        with pytest.raises(ValueError, match="run in this walkthrough"):
            viewer.render(first, narrative=story)
        for step, error in (
            (first.attempts[2], "this execution"),
            (second.attempts[1], "same Circle"),
        ):
            other = replace(receipt, at=viewer.Focus(step=step, member=jo))
            invalid = replace(story, chapters=(replace(chapter, visual=other),))
            with pytest.raises(ValueError, match=error):
                viewer.render(first, second, narrative=invalid)


def test_receipt_needs_the_bill_at_both_events() -> None:
    result = run(case_correct_settled_rent)
    before = viewer.Focus(step=result.attempts[0], member=jo)
    case = viewer.Case(result, interpretation=PAINT_NOTE)
    for at, reference_at in ((before, None), (None, before)):
        receipt = viewer.Receipt(expense="september-rent", reference=result, at=reference_at)
        chapter = viewer.Chapter(
            run=result, at=at, title="Rent", narration="September rent.", visual=receipt
        )
        with pytest.raises(ValueError, match="september-rent"):
            viewer.render(case, narrative=viewer.Narrative(chapters=(chapter,)))


def test_chapter_can_inspect_a_rejection_without_creating_a_review_focus() -> None:
    result = run(case_rejected_edit_preserves_settlement)
    rejected = result.focus
    assert rejected is not None and isinstance(rejected.observation, Rejected)
    assert result.attempts[-1] is rejected
    with pytest.raises(ValueError, match="does not belong"):
        viewer.Focus(step=rejected, member=member("Guest", id=99))
    case = viewer.Case(result, interpretation=PAINT_NOTE)
    chapter = viewer.Chapter(
        run=result,
        at=viewer.Focus(step=rejected, member=maya),
        title="Rejected",
        narration="The agreement stays in place.",
        visual=viewer.Receipt(
            expense="september-rent",
            reference=result,
            at=viewer.Focus(step=result.attempts[1], member=maya),
        ),
    )
    data = viewer_payload(viewer.render(case, narrative=viewer.Narrative(chapters=(chapter,))))
    (page,) = data["narrative"]["pages"]
    assert page["at"]["position"] == 4
    assert page["reference"]["position"] == 2
    assert page["at"]["member"]["name"] == maya.name
    assert data["stories"][0]["focus"]["member_id"] == jo.id
