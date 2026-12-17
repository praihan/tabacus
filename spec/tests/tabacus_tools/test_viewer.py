"""Rendering individual runs with their focus, interpretation and comparison links."""

from dataclasses import replace
from inspect import Parameter, signature
from pathlib import Path
from unittest.mock import patch

import pytest

from casebook import (
    GroupedSteps,
    Steps,
    circle,
    day,
    dollars,
    expect,
    expense,
    group,
    in_group,
    instant,
    member,
    scenario,
)
from casebook.execution import run
from casebook.results import Rejected
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import september_rent_due
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint
from scenarios.splits.test_corrections import (
    case_correct_settled_rent,
    case_correction_stops_at_next_definition,
)
from tabacus_tools import replay, viewer

from .helpers import PAINT_NOTE, verify_story, viewer_payload


def test_only_the_recorded_evidence_is_positional() -> None:
    for constructor in (viewer.Case, viewer.Focus, viewer.Chapter, viewer.Receipt):
        evidence, *options = signature(constructor).parameters.values()
        assert evidence.kind is Parameter.POSITIONAL_OR_KEYWORD
        assert all(option.kind is Parameter.KEYWORD_ONLY for option in options)


def test_render_preserves_a_failed_check_and_keeps_the_title_inert() -> None:
    @scenario(id="test.unpaid", start=september_rent_due)
    def unpaid() -> Steps:
        """Is Jo settled?"""
        yield expect(jo.is_settled())

    result = run(unpaid)
    title = "Rent </template> & <!-- evidence -->"
    fragment = viewer.render(result, title=title)
    assert title not in fragment
    payload = viewer_payload(fragment)
    assert payload["title"] == title
    (story,) = payload["stories"]
    assert story["focus"] is None
    assert not story["passed"]
    failed = story["steps"][-1]
    assert failed["before"] == failed["after"]
    assert failed["focus_member_id"] is None and failed["commentary"] is None
    snapshot = story["states"][failed["after"]]
    assert snapshot["balances"][str(jo.id)] == -40_000
    assert failed["observation"] == {"kind": "Comparison", "expected": 0, "actual": -40_000}


def test_temporary_focus_uses_the_actual_attempt_in_its_circle() -> None:
    result = run(case_two_receipts_named_paint)
    # The Studio action between the Home edits is in another Circle.
    correction = result.attempts[2]
    focus = viewer.Focus(correction, member=jo)
    case = viewer.Case(result, label="Home", at=focus, interpretation=PAINT_NOTE)
    (story,) = viewer_payload(viewer.render(case))["stories"]
    recorded = story["focus"]
    assert recorded["group_key"] == "home" and recorded["event"] == 2
    assert recorded["member_id"] == jo.id
    assert recorded["interpretation"]["question"] == PAINT_NOTE.question
    assert recorded["compare_to"] is None
    plain = viewer.Case(result, at=focus)
    (plain_story,) = viewer_payload(viewer.render(plain))["stories"]
    assert plain_story["focus"] == {**recorded, "interpretation": None}
    assert result.focus is None and story["steps"][2]["focus_member_id"] is None

    with pytest.raises(ValueError, match="does not belong"):
        viewer.Focus(correction, member=member("Guest", id=99))
    assert result.attempts == result.steps[:3]


def test_temporary_focus_rejects_an_equal_step_from_another_execution() -> None:
    first = run(case_two_receipts_named_paint)
    second = run(case_two_receipts_named_paint)
    assert first == second
    focus = viewer.Focus(first.attempts[2], member=jo)
    with pytest.raises(ValueError, match="this execution"):
        viewer.Case(second, at=focus, interpretation=PAINT_NOTE)


def test_casebook_focus_cannot_be_replaced_by_the_walkthrough() -> None:
    result = run(case_correct_settled_rent)
    focus = viewer.Focus(result.attempts[0], member=maya)
    with pytest.raises(ValueError, match="already has a Casebook focus"):
        viewer.Case(result, at=focus, interpretation=PAINT_NOTE)


def test_plain_replay_opens_at_the_casebook_focus_without_an_interpretation() -> None:
    result = run(case_correct_settled_rent)
    (story,) = viewer_payload(viewer.render(result))["stories"]
    assert result.focus is not None
    assert story["focus"] == {
        "group_key": result.focus.location.group_key,
        "event": result.attempts.index(result.focus) + 1,
        "member_id": jo.id,
        "interpretation": None,
        "compare_to": None,
    }


def test_comparison_links_require_a_different_run_in_the_walkthrough() -> None:
    result = run(case_correct_settled_rent)
    other = run(case_correction_stops_at_next_definition)
    case = viewer.Case(result, interpretation=PAINT_NOTE, compare_to=other)
    with pytest.raises(ValueError, match="cannot link to itself"):
        replace(case, compare_to=result)
    with pytest.raises(ValueError, match="run in this walkthrough"):
        other_case = viewer.Case(replace(other), interpretation=PAINT_NOTE)
        viewer.render(case, other_case)
    with pytest.raises(ValueError, match="only once"):
        viewer.render(case, case)


def test_case_settings_follow_the_run_in_menu_order() -> None:
    marked = run(case_correct_settled_rent)
    plain = run(case_two_receipts_named_paint)
    case = viewer.Case(marked, label="Rent", interpretation=PAINT_NOTE, compare_to=plain)
    left, right = viewer_payload(viewer.render(case, plain))["stories"]
    assert left["label"] == "Rent" and right["label"] == plain.title
    assert left["focus"]["compare_to"] == right["case_id"]
    assert right["focus"] is None
    assert viewer_payload(viewer.render(plain, case))["stories"] == [right, left]
    with pytest.raises(ValueError, match="nonempty label"):
        replace(case, label=" ")


def test_casebook_and_viewer_show_the_same_attempt_in_the_right_circle(inbox: Path) -> None:
    @scenario(
        id="example.paint",
        start={
            "home": circle("Home", members=(maya, jo)),
            "studio": circle("Studio", members=(maya, jo)),
        },
    )
    def paint() -> GroupedSteps:
        """Home's correction precedes a later Studio payment."""
        home, studio = in_group("home"), in_group("studio")
        bill = expense("paint")
        date = day("2026-11-07")
        noon = instant("2026-11-07 12:00Z")
        yield home(
            maya.pays_for(bill.id, dollars(20), on=date, split={jo: 1}).recorded_by(maya, at=noon)
        )
        yield studio(
            jo.pays_for(bill.id, dollars(50), on=date, split={maya: 1}).recorded_by(jo, at=noon)
        )
        yield home(bill.correct_charge(dollars(12)).recorded_by(jo, at=noon).focus_on(jo))
        yield home(expect(jo.owes(dollars(12))))
        yield studio(maya.pays(jo, dollars(50), on=date, id="studio").recorded_by(maya, at=noon))

    checked = verify_story(inbox, paint)
    assert not checked.issues
    with patch.object(replay, "run", side_effect=AssertionError):
        (result,) = checked.for_review().runs
        circles = result.at_focus()
        fragment = viewer.render_finding(checked, example_note=PAINT_NOTE)
    assert circles["studio"].balances[jo].cents == 5000
    assert result.final["studio"].balances[jo].cents == 0
    assert circles["home"] is result.final["home"]
    (story,) = viewer_payload(fragment)["stories"]
    guidance = story["focus"]
    assert guidance["group_key"] == "home" and guidance["event"] == 2
    assert guidance["interpretation"]["question"] == PAINT_NOTE.question
    assert story["story_id"] == result.story_id


@pytest.mark.parametrize("insert_trial", [False, True])
def test_focus_follows_the_action_past_setup_and_an_inserted_rejection(
    inbox: Path, insert_trial: bool
) -> None:
    note = "Previous receipt </template> & <script>"
    claim = "Jo owes $12 after the second correction."

    @scenario(id="example.repeat", start=circle("Home", members=(maya, jo)))
    def corrections() -> Steps:
        """The same receipt changes twice, followed by a third correction."""
        bill = expense("paint")
        date = day("2026-11-07")
        noon = instant("2026-11-07 12:00Z")
        yield maya.pays_for(bill.id, dollars(20), on=date, split={jo: 1}).recorded_by(maya, at=noon)
        yield bill.correct_charge(dollars(18)).recorded_by(jo, at=noon).with_note(note)
        if insert_trial:
            yield expect(
                group.rejects(
                    jo.pays(jo, dollars(1), on=date, id="self").recorded_by(jo, at=noon),
                    because="A payment needs two distinct members.",
                )
            )
        yield expect(jo.owes(dollars(18)))
        yield bill.correct_charge(dollars(12)).recorded_by(jo, at=noon).focus_on(jo, note=claim)
        yield expect(jo.owes(dollars(12)))
        yield bill.correct_charge(dollars(8)).recorded_by(jo, at=noon).with_note("Later receipt.")

    verified = verify_story(inbox, corrections)
    assert not verified.issues
    (result,) = verified.runs
    point = result.focus
    assert point and point.focus_member
    fragment = viewer.render_finding(verified, example_note=PAINT_NOTE)
    assert note not in fragment
    data = viewer_payload(fragment)
    focus = data["stories"][0]["focus"]
    assert focus["event"] == (4 if insert_trial else 3)
    assert focus["member_id"] == point.focus_member.id == jo.id
    assert point.after.balances[jo].cents == -1200
    assert point.commentary == claim
    steps = data["stories"][0]["steps"]
    assert [s["commentary"] for s in steps if s["commentary"]] == [note, claim, "Later receipt."]
    assert [s["commentary"] for s in steps if s["focus_member_id"] == jo.id] == [claim]
    assert focus["interpretation"]["question"] == PAINT_NOTE.question


def test_unmarked_ending_has_no_interpretation() -> None:
    result = run(case_two_receipts_named_paint)
    assert viewer_payload(viewer.render(result))["stories"][0]["focus"] is None
    with pytest.raises(ValueError, match="needs a focus"):
        viewer.Case(result, interpretation=PAINT_NOTE)
    with pytest.raises(ValueError, match="needs a focus"):
        viewer.Case(result, compare_to=run(case_correct_settled_rent))


def test_expected_rejection_is_a_passing_uncommitted_event(inbox: Path) -> None:
    @scenario(id="example.rejection", start=circle("Home", members=(jo, maya)))
    def rejected() -> Steps:
        """Jo tries a zero payment."""
        trial = jo.pays(maya, dollars(0), on=day("2026-09-01"), id="zero").recorded_by(
            jo, at=instant("2026-09-01 12:00Z")
        )
        yield expect(
            group.rejects(
                trial, because="A payment amount must be a positive number of whole cents."
            )
        ).focus_on(jo)

    checked = verify_story(inbox, rejected)
    assert not checked.issues
    point = checked.runs[0].focus
    assert point and point.passed and isinstance(point.observation, Rejected)
    assert point.before is point.after and not point.after.payments
    assert "positive" in point.observation.reason
