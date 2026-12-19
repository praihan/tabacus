"""Chapter and receipt destinations within recorded walkthroughs."""

from dataclasses import replace
from html import escape, unescape
from pathlib import Path
from unittest.mock import patch

import pytest

from casebook import expense, member, payment
from casebook.execution import run
from casebook.results import Rejected
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import rent_payment
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint
from scenarios.settlement.test_plans import case_half_payment_changes_both_recipients
from scenarios.splits.test_corrections import (
    case_correct_settled_rent,
    case_rejected_edit_preserves_settlement,
)
from tabacus_tools import replay, research, viewer
from tabacus_tools.viewer._chapters import pages
from tabacus_tools.viewer._timeline import timelines

from .helpers import PAINT_NOTE, verify_rent_pair


def test_chapters_use_the_verified_replay_without_changing_either_focus(inbox: Path) -> None:
    checked = verify_rent_pair(inbox)
    selected = checked.for_review()
    assert isinstance(selected, research.ReviewCases) and selected.control is not None
    example, control = selected.example, selected.control
    installment = example.recorded_step(rent_payment)
    chapter = viewer.Chapter(
        example,
        title="September",
        narration="Jo pays Maya.",
        at=viewer.Focus(installment, member=maya),
        visual="payments",
    )
    receipt = viewer.Receipt(control, expense="september-rent")
    story = viewer.Narrative(
        headline="Rent </template> & <!-- chapters -->",
        chapters=(
            chapter,
            replace(chapter, at=None, title="Correction", visual=receipt),
            replace(chapter, at=None, run=control, title="October", kind="comparison"),
        ),
    )
    note = "Jo's share rose. Her payment stands."
    plain = viewer.render_finding(checked, example_note=note, control_note=note)
    with patch.object(replay, "run_file", side_effect=AssertionError("unexpected execution")):
        page = viewer.render_finding(checked, example_note=note, control_note=note, narrative=story)
    assert story.headline and story.headline not in page
    assert escape(story.headline) in page
    assert "chapter-sheet" in page and "chapter-sheet" not in plain
    assert note in unescape(page) and note in unescape(plain)

    runs = timelines((example, control))
    left, right = runs.values()
    paid, corrected, contrast = pages(story, runs)
    assert paid.at.run is corrected.at.run is example
    assert paid.at.stop.attempt is installment and paid.at.stop.position == 3
    assert paid.at.member == maya
    assert paid.chapter.visual == "payments" and paid.reference is None
    assert corrected.chapter.visual is receipt
    assert corrected.reference == contrast.at and contrast.at.run is control
    assert left.focus and corrected.at.stop is left.focus.stop
    assert corrected.at.stop.position == 4 and corrected.at.member == jo
    assert right.focus and contrast.at.stop is right.focus.stop
    assert contrast.at.stop.position == 6
    assert left.focus.member == right.focus.member == jo


def test_navigation_labels_follow_the_chapter_role_unless_overridden() -> None:
    result = run(case_correct_settled_rent)
    chapter = viewer.Chapter(result, title="Rent", narration="Jo paid her original share.")
    contrast = replace(chapter, title="Equal shares", kind="comparison")
    assessment = replace(chapter, title="A reopened balance", kind="assessment")
    story = viewer.Narrative(chapters=(chapter, contrast, assessment))

    selected = timelines((result,))

    def labels(narrative: viewer.Narrative) -> list[str]:
        return [page.label for page in pages(narrative, selected)]

    assert labels(story) == ["Rent", "Compare", "Assessment"]
    custom = replace(
        story,
        chapters=(replace(contrast, label="Split"), chapter, replace(assessment, label="Impact")),
    )
    assert labels(custom) == ["Split", "Rent", "Impact"]
    with pytest.raises(ValueError, match="requires a caption"):
        replace(chapter, caption_label="Why?")
    with pytest.raises(ValueError, match="nonempty caption"):
        replace(chapter, caption=" ")


def test_plan_change_uses_the_attempt_that_switches_another_members_recipient() -> None:
    result = run(case_half_payment_changes_both_recipients)
    installment = result.recorded_step(payment("half"))
    ana = installment.before.suggestions[0].sender
    assert installment.before.balances[ana] == installment.after.balances[ana]
    chapter = viewer.Chapter(
        result,
        at=viewer.Focus(installment, member=ana),
        title="Ana still owes $10",
        narration="Bo paid half. Ana's suggested recipient changed.",
        visual="plan-change",
    )
    selected = timelines((result,))
    (page,) = pages(viewer.Narrative(chapters=(chapter,)), selected)
    assert selected[id(result)].focus is None
    assert page.chapter.visual == "plan-change" and page.at.member == ana
    event = page.at.stop
    assert event.attempt is installment
    assert event.before.suggestions[0].recipient.name == "Dev"
    assert event.state.suggestions[0].recipient.name == "Cy"
    assert list(event.state.payments) == ["half"]


def test_chapters_require_the_selected_execution_and_a_real_attempt() -> None:
    first = run(case_two_receipts_named_paint)
    second = run(case_two_receipts_named_paint)
    assert first == second and first is not second
    home = viewer.Focus(first.attempts[2], member=jo)
    chapter = viewer.Chapter(first, at=home, title="Home", narration="The price fell.")
    story = viewer.Narrative(chapters=(chapter,))
    with pytest.raises(ValueError, match="run in this walkthrough"):
        viewer.render(second, narrative=story)
    with pytest.raises(ValueError, match="this execution"):
        viewer.render(second, narrative=replace(story, chapters=(replace(chapter, run=second),)))
    with pytest.raises(ValueError, match="no focus"):
        viewer.render(first, narrative=replace(story, chapters=(replace(chapter, at=None),)))
    with pytest.raises(ValueError, match="at least one chapter"):
        viewer.Narrative(chapters=())

    studio = viewer.Focus(second.attempts[1], member=maya)
    contrast = replace(chapter, run=second, at=studio, title="Studio")
    selected = timelines((viewer.Case(second, label="Other"), viewer.Case(first, label="Original")))
    a, b = pages(replace(story, chapters=(chapter, contrast)), selected)
    assert a.at.run is first and b.at.run is second
    assert (a.at.stop.group, a.at.stop.state.name, a.at.stop.position) == ("home", "Home", 2)
    assert (b.at.stop.group, b.at.stop.state.name, b.at.stop.position) == ("studio", "Studio", 1)


def test_receipt_tracks_a_specific_run_and_circle_across_menu_orders() -> None:
    first = run(case_two_receipts_named_paint)
    second = run(case_two_receipts_named_paint)
    original = viewer.Case(first, label="Original")
    corrected = viewer.Case(second, label="Corrected")
    receipt = viewer.Receipt(
        second, expense="paint", at=viewer.Focus(second.attempts[2], member=jo)
    )
    chapter = viewer.Chapter(
        first,
        at=viewer.Focus(first.recorded_step(expense("paint"), group="home"), member=maya),
        title="Home",
        narration="Maya entered the higher price.",
        visual=receipt,
    )
    story = viewer.Narrative(chapters=(chapter,))
    for cases in ((original, corrected), (corrected, original)):
        (page,) = pages(story, timelines(cases))
        assert page.at.run is first and page.at.stop.position == 1
        reference = page.reference
        assert reference is not None and reference.run is second
        assert reference.stop.group == "home" and reference.stop.state.name == "Home"
        assert reference.stop.position == 2 and reference.member == jo
        assert reference.stop.attempt is second.attempts[2]

    with pytest.raises(ValueError, match="run in this walkthrough"):
        viewer.render(first, narrative=story)
    for step, error in (
        (first.attempts[2], "this execution"),
        (second.attempts[1], "same Circle"),
    ):
        other = replace(receipt, at=viewer.Focus(step, member=jo))
        invalid = replace(story, chapters=(replace(chapter, visual=other),))
        with pytest.raises(ValueError, match=error):
            viewer.render(first, second, narrative=invalid)


def test_receipt_needs_the_bill_at_both_events() -> None:
    result = run(case_correct_settled_rent)
    before = viewer.Focus(result.attempts[0], member=jo)
    case = viewer.Case(result, note=PAINT_NOTE)
    for at, reference_at in ((before, None), (None, before)):
        receipt = viewer.Receipt(result, expense="september-rent", at=reference_at)
        chapter = viewer.Chapter(
            result, at=at, title="Rent", narration="September rent.", visual=receipt
        )
        with pytest.raises(ValueError, match="september-rent"):
            viewer.render(case, narrative=viewer.Narrative(chapters=(chapter,)))


def test_chapter_can_inspect_a_rejection_without_creating_a_review_focus() -> None:
    result = run(case_rejected_edit_preserves_settlement)
    rejected = result.focus
    assert rejected is not None and isinstance(rejected.observation, Rejected)
    assert result.attempts[-1] is rejected
    with pytest.raises(ValueError, match="does not belong"):
        viewer.Focus(rejected, member=member("Guest", id=99))
    case = viewer.Case(result, note=PAINT_NOTE)
    chapter = viewer.Chapter(
        result,
        at=viewer.Focus(rejected, member=maya),
        title="Rejected",
        narration="The agreement stays in place.",
        visual=viewer.Receipt(
            result,
            expense="september-rent",
            at=viewer.Focus(result.attempts[1], member=maya),
        ),
    )
    selected = timelines((case,))
    (page,) = pages(viewer.Narrative(chapters=(chapter,)), selected)
    assert page.at.stop.attempt is rejected and page.at.stop.position == 4
    assert page.reference and page.reference.stop.position == 2
    assert page.at.member == maya
    focus = selected[id(result)].focus
    assert focus and focus.stop is page.at.stop and focus.member == jo
