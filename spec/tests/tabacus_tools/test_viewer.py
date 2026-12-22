"""Rendering individual runs with their focus, interpretation and comparison links."""

from dataclasses import replace
from html import escape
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
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint
from scenarios.splits.test_corrections import (
    case_correct_settled_rent,
    case_correction_stops_at_next_definition,
)
from tabacus_tools import replay, viewer
from tabacus_tools.viewer._timeline import Timeline, timelines

from .helpers import PAINT_NOTE, verify_story


def test_temporary_focus_uses_the_actual_attempt_in_its_circle() -> None:
    result = run(case_two_receipts_named_paint)
    # The Studio action between the Home edits is in another Circle.
    correction = result.attempts[2]
    focus = viewer.Focus(correction, member=jo)
    case = viewer.Case(result, label="Home", at=focus, note=PAINT_NOTE)
    timeline = Timeline(case)
    recorded = timeline.focus
    assert recorded is not None and recorded.stop is timeline.circles["home"][2]
    assert recorded.stop.attempt is correction and recorded.member == jo
    fragment = viewer.render(case, run(case_two_receipts_named_paint))
    assert fragment.count(PAINT_NOTE) == 1
    assert "About Jo · AI note" in fragment
    assert (
        fragment.index('data-group="home"')
        < fragment.index(PAINT_NOTE)
        < fragment.index('data-group="studio"')
    )
    with pytest.raises(ValueError, match="nonempty"):
        replace(case, note=" ")
    plain = replace(case, note=None)
    assert Timeline(plain).focus == recorded
    assert PAINT_NOTE not in viewer.render(plain)
    assert result.focus is None and correction.focus_member is None

    with pytest.raises(ValueError, match="does not belong"):
        viewer.Focus(correction, member=member("Guest", id=99))


def test_plain_replay_preserves_the_casebook_focus() -> None:
    result = run(case_correct_settled_rent)
    (timeline,) = timelines((result,)).values()
    assert result.focus is not None and timeline.focus is not None
    stop = timeline.focus.stop
    assert stop.attempt is result.focus and stop.group == result.focus.location.group_key
    assert stop.position == result.attempts.index(result.focus) + 1
    assert timeline.focus.member == jo
    assert timeline.case.note is None and timeline.case.compare_to is None
    with pytest.raises(ValueError, match="already has a Casebook focus"):
        viewer.Case(result, at=viewer.Focus(result.attempts[0], member=maya))


def test_comparison_links_require_a_different_run_in_the_walkthrough() -> None:
    result = run(case_correct_settled_rent)
    other = run(case_correction_stops_at_next_definition)
    case = viewer.Case(result, note=PAINT_NOTE, compare_to=other)
    with pytest.raises(ValueError, match="cannot link to itself"):
        replace(case, compare_to=result)
    with pytest.raises(ValueError, match="run in this walkthrough"):
        other_case = viewer.Case(replace(other), note=PAINT_NOTE)
        viewer.render(case, other_case)
    with pytest.raises(ValueError, match="only once"):
        viewer.render(case, case)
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
        yield home(bill.correct(dollars(12)).recorded_by(jo, at=noon).focus_on(jo))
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
    assert PAINT_NOTE in fragment and result.story_id in fragment


@pytest.mark.parametrize("insert_trial", [False, True])
def test_focus_follows_the_action_past_setup_and_an_inserted_rejection(insert_trial: bool) -> None:
    commentary = "Previous receipt </template> & <script>"
    claim = "Jo owes $12 after the second correction."

    @scenario(id="example.repeat", start=circle("Home", members=(maya, jo)))
    def corrections() -> Steps:
        """The same receipt changes twice, followed by a third correction."""
        bill = expense("paint")
        date = day("2026-11-07")
        noon = instant("2026-11-07 12:00Z")
        yield maya.pays_for(bill.id, dollars(20), on=date, split={jo: 1}).recorded_by(maya, at=noon)
        yield bill.correct(dollars(18)).recorded_by(jo, at=noon).with_commentary(commentary)
        if insert_trial:
            yield (
                jo.pays(jo, dollars(1), on=date, id="self")
                .recorded_by(jo, at=noon)
                .expect_rejection(because="A payment needs two distinct members.")
            )
        yield expect(jo.owes(dollars(18)))
        yield bill.correct(dollars(12)).recorded_by(jo, at=noon).focus_on(jo, commentary=claim)
        yield expect(jo.owes(dollars(12)))
        yield bill.correct(dollars(8)).recorded_by(jo, at=noon).with_commentary("Later receipt.")

    result = run(corrections)
    assert result.passed
    point = result.focus
    assert point and point.focus_member
    fragment = viewer.render(viewer.Case(result, note=PAINT_NOTE))
    assert commentary not in fragment
    timeline = Timeline(viewer.Case(result))
    focus = timeline.focus
    assert focus is not None and focus.stop.attempt is point
    assert focus.stop.position == (4 if insert_trial else 3)
    assert focus.member == point.focus_member == jo
    assert point.after.balances[jo].cents == -1200
    assert focus.stop.commentary == claim
    stops = timeline.circles[None]
    assert [s.commentary for s in stops if s.commentary] == [commentary, claim, "Later receipt."]
    assert [a.commentary for a in result.attempts if a.focus_member == jo] == [claim]
    assert (
        fragment.index(escape(commentary))
        < fragment.index(claim)
        < fragment.index("Later receipt.")
    )
    assert PAINT_NOTE in fragment


def test_unmarked_ending_has_no_interpretation() -> None:
    result = run(case_two_receipts_named_paint)
    assert Timeline(viewer.Case(result)).focus is None
    with pytest.raises(ValueError, match="needs a focus"):
        viewer.Case(result, note=PAINT_NOTE)
    with pytest.raises(ValueError, match="needs a focus"):
        viewer.Case(result, compare_to=run(case_correct_settled_rent))
