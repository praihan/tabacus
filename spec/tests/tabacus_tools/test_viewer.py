"""Rendering individual runs with their focus, interpretation and comparison links."""

from dataclasses import replace
from html import escape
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
from tabacus_tools.viewer._formatting import Names
from tabacus_tools.viewer._timeline import Timeline, timelines
from tabacus_tools.viewer.components.checks import check_text

from .helpers import PAINT_NOTE, verify_story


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
    assert escape(title, quote=False) in fragment
    timeline = Timeline(viewer.Case(result))
    assert not result.passed and timeline.focus is None
    failed = timeline.circles[None][-1]
    assert failed.state is result.final[None]
    assert failed.state.balances[jo].cents == -40_000
    assert failed.commentary is None
    check = result.steps[-1]
    assert check.before is check.after and failed.checks[-1] is check
    assert check_text(check, Names(failed.state)) == [
        "Jo",
        "Expected · Settled",
        "Observed · Owes $400",
    ]


def test_temporary_focus_uses_the_actual_attempt_in_its_circle() -> None:
    result = run(case_two_receipts_named_paint)
    # The Studio action between the Home edits is in another Circle.
    correction = result.attempts[2]
    focus = viewer.Focus(correction, member=jo)
    case = viewer.Case(result, label="Home", at=focus, interpretation=PAINT_NOTE)
    timeline = Timeline(case)
    recorded = timeline.focus
    assert recorded is not None and recorded.stop is timeline.circles["home"][2]
    assert recorded.stop.attempt is correction and recorded.member == jo
    assert PAINT_NOTE.question in viewer.render(case)
    plain = replace(case, interpretation=None)
    assert Timeline(plain).focus == recorded
    assert PAINT_NOTE.question not in viewer.render(plain)
    assert result.focus is None and correction.focus_member is None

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
    (timeline,) = timelines((result,)).values()
    assert result.focus is not None and timeline.focus is not None
    stop = timeline.focus.stop
    assert stop.attempt is result.focus and stop.group == result.focus.location.group_key
    assert stop.position == result.attempts.index(result.focus) + 1
    assert timeline.focus.member == jo
    assert timeline.case.interpretation is None and timeline.case.compare_to is None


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
    rent, paint = timelines((case, plain)).values()
    assert rent.case is case and rent.case.compare_to is paint.case.run
    assert paint.focus is None
    first, second = timelines((plain, case)).values()
    assert first.case.run is plain and second.case is case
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
    focus = Timeline(viewer.Case(result)).focus
    assert focus is not None and focus.stop.state is circles["home"]
    assert focus.stop.group == "home" and focus.stop.position == 2 and focus.member == jo
    assert PAINT_NOTE.question in fragment and result.story_id in fragment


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
            yield (
                jo.pays(jo, dollars(1), on=date, id="self")
                .recorded_by(jo, at=noon)
                .expect_rejection(because="A payment needs two distinct members.")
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
    timeline = Timeline(viewer.Case(result))
    focus = timeline.focus
    assert focus is not None and focus.stop.attempt is point
    assert focus.stop.position == (4 if insert_trial else 3)
    assert focus.member == point.focus_member == jo
    assert point.after.balances[jo].cents == -1200
    assert focus.stop.commentary == claim
    stops = timeline.circles[None]
    assert [s.commentary for s in stops if s.commentary] == [note, claim, "Later receipt."]
    assert [a.commentary for a in result.attempts if a.focus_member == jo] == [claim]
    assert fragment.index(escape(note)) < fragment.index(claim) < fragment.index("Later receipt.")
    assert PAINT_NOTE.question in fragment


def test_unmarked_ending_has_no_interpretation() -> None:
    result = run(case_two_receipts_named_paint)
    assert Timeline(viewer.Case(result)).focus is None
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
        yield trial.expect_rejection(
            because="A payment amount must be a positive number of whole cents."
        ).focus_on(jo)

    checked = verify_story(inbox, rejected)
    assert not checked.issues
    point = checked.runs[0].focus
    assert point and point.passed and isinstance(point.observation, Rejected)
    assert point.before is point.after and not point.after.payments
    assert "positive" in point.observation.reason
