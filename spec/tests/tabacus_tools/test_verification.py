"""Evidence, repeatability and diagnostics for failed or invalid stories."""

from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import pytest

from casebook import Scenario, Steps, circle, day, dollars, expect, instant, member, scenario
from casebook.execution import run
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import september_rent_due
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint
from scenarios.splits.test_corrections import case_correct_settled_rent
from tabacus_tools import replay, research, viewer

from .helpers import PAINT_NOTE, rent_folder, unpaid_rent, verify_story


def test_verify_all_reloads_each_file_twice_and_isolates_broken_stories(inbox: Path) -> None:
    first = rent_folder(inbox / "rent")
    other = rent_folder(inbox / "water")
    with patch.object(replay, "run_path", wraps=replay.run_path) as load:
        assert not research.verify_all()
        assert [call.args[0] for call in load.call_args_list] == [
            str(path / "cases.py") for path in (first, first, other, other)
        ]

    (first / "cases.py").write_text("invalid python", encoding="utf8")
    with patch.object(replay, "run", wraps=run) as execute:
        (issue,) = research.verify_all()
        assert issue.name == "rent" and "SyntaxError" in issue.message
        assert execute.call_count == 2


def test_findings_check_reports_unmet_expectations_and_fails_on_blockers(
    capsys: pytest.CaptureFixture[str],
) -> None:
    failure = research.Issue("rent", "failure", "Jo still owes $400.")
    with patch.object(research, "verify_all", return_value=[failure]):
        assert research._check_findings() == 0
    assert "Jo still owes $400." in capsys.readouterr().out

    broken = research.Issue("bills", "authoring", "Unknown example.")
    unstable = research.Issue("lunch", "unstable", "Different balances.")
    for blocker in (broken, unstable):
        with patch.object(research, "verify_all", return_value=[failure, blocker]):
            assert research._check_findings() != 0
        output = capsys.readouterr().out
        assert failure.name in output and blocker.name in output and blocker.message in output


def test_lost_research_focus_is_reported_instead_of_showing_the_ending(inbox: Path) -> None:
    checked = verify_story(inbox, case_two_receipts_named_paint)
    (blocker,) = checked.blockers
    assert blocker.kind == "authoring" and "needs a focus" in blocker.message
    assert not checked.failures
    with pytest.raises(ValueError, match="did not reach a focus"):
        checked.runs[0].at_focus()
    with pytest.raises(ValueError, match="needs a focus"):
        checked.for_review()
    with pytest.raises(ValueError, match="needs a focus"):
        viewer.render_finding(checked)


def test_a_failure_only_on_the_second_replay_is_explained(inbox: Path) -> None:
    item = research.read_finding(rent_folder(inbox / "rent"))

    @scenario(id=item.example, start=september_rent_due)
    def unpaid() -> Steps:
        """Jo hasn't paid."""
        yield expect(jo.is_settled())

    with patch.object(replay, "_scenarios_in", side_effect=[[case_correct_settled_rent], [unpaid]]):
        checked = item.verify()

    assert checked.runs[0].passed
    (blocker,) = checked.blockers
    (failure,) = checked.failures
    assert checked.issues == (blocker, failure)
    assert blocker.kind == "unstable" and "400" in failure.message
    with pytest.raises(ValueError, match="unstable"):
        checked.for_review()
    with pytest.raises(ValueError, match="unstable"):
        viewer.render_finding(checked, example_note=PAINT_NOTE)


def test_unchanged_failure_is_reported_once_when_another_story_changes(inbox: Path) -> None:
    item = research.read_finding(rent_folder(inbox / "rent"))

    failed = run(unpaid_rent)
    passing = run(case_correct_settled_rent)
    changed = replace(passing, title="A different title")
    with patch.object(replay, "run_file", side_effect=[[failed, passing], [failed, changed]]):
        checked = item.verify()
    assert [issue.kind for issue in checked.issues] == ["failure", "unstable"]
    assert checked.runs == (failed, passing)


def test_story_error_keeps_the_casebook_location_and_any_first_run(inbox: Path) -> None:
    item = research.read_finding(rent_folder(inbox / "rent"))

    @scenario(id=item.example, start=september_rent_due)
    def broken() -> Steps:
        """Jo checks her rent."""
        yield expect(jo.owes(dollars(400)))
        raise ValueError("missing payment date")

    with patch.object(replay, "_scenarios_in", side_effect=[[case_correct_settled_rent], [broken]]):
        checked = item.verify()
    assert checked.runs == (run(case_correct_settled_rent),)
    (issue,) = checked.blockers
    assert issue.kind == "authoring" and not checked.failures
    assert "ValueError: missing payment date" in issue.message
    location = f"Casebook {item.example}, step 2: Jo checks her rent."
    assert location in issue.message
    with pytest.raises(ValueError, match="step 2"):
        checked.for_review()

    with patch.object(replay, "_scenarios_in", return_value=[broken]):
        assert research.verify_all() == [issue]
        folder = research.reopen("rent")
        with pytest.raises(ValueError, match="step 2"):
            research.complete(folder)
    assert research.unfinished() == [inbox / "WIP-rent"]


def test_comparison_bug_propagates_and_leaves_work_in_place(inbox: Path) -> None:
    rent_folder(inbox / "rent")
    folder = rent_folder(research.start("bills"))
    bug = ValueError("comparison bug")
    with patch.object(replay, "first_difference", side_effect=bug):
        with pytest.raises(ValueError, match="comparison bug") as error:
            research.verify_all()
        assert error.value is bug
        with pytest.raises(ValueError, match="comparison bug") as error:
            research.complete(folder)
        assert error.value is bug
    assert research.unfinished() == [folder]


def test_reporting_bug_propagates_instead_of_becoming_an_authoring_issue(inbox: Path) -> None:
    with (
        patch.object(research, "render_failure", side_effect=RuntimeError("reporting bug")),
        pytest.raises(RuntimeError, match="reporting bug"),
    ):
        verify_story(inbox, unpaid_rent)


def test_failed_variation_does_not_hide_an_invalid_example(inbox: Path) -> None:
    rent_folder(inbox / "rent")

    with patch.object(replay, "_scenarios_in", return_value=[unpaid_rent]):
        checked = research.finding("rent").verify()
    assert not checked.runs[0].passed
    assert checked.failures and checked.blockers
    with pytest.raises(ValueError, match="Unknown case"):
        checked.for_review()
    with pytest.raises(ValueError, match="Unknown case"):
        viewer.render_finding(checked)


def test_verification_explains_the_first_changed_step_without_rendering(inbox: Path) -> None:
    result = run(case_correct_settled_rent)
    point = result.focus
    assert point is not None
    steps = tuple(
        replace(step, commentary="Different explanation") if step is point else step
        for step in result.steps
    )
    changed = replace(result, steps=steps)
    folder = rent_folder(research.start("rent"))
    with (
        patch.object(replay, "run_file", side_effect=[[result], [changed]]),
        patch.object(viewer, "render", side_effect=AssertionError("rendered")),
        patch.object(viewer, "render_finding", side_effect=AssertionError("rendered")),
        pytest.raises(ValueError, match="unstable") as error,
    ):
        research.complete(folder)
    assert str(error.value) == (
        f"unstable · {result.story_id} · scenario step {point.location.number} — commentary changed."
    )
    assert research.unfinished() == [folder]


def test_unstable_display_names_block_completion(inbox: Path) -> None:
    folder = rent_folder(research.start("rent"))

    def declaration(name: str) -> list[Scenario]:
        person = member(name, id=1)

        @scenario(id=case_correct_settled_rent.id, start=circle("Home", members=[person, jo]))
        def case_person() -> Steps:
            """Everyone starts settled."""
            yield expect(person.is_settled())
            yield (
                person.pays(jo, dollars(1), on=day("2026-12-12"), id="one")
                .recorded_by(person, at=instant("2026-12-12 12:00Z"))
                .focus_on(jo)
            )

        return [case_person]

    with (
        patch.object(
            replay, "_scenarios_in", side_effect=[declaration("Maya"), declaration("May")]
        ),
        pytest.raises(ValueError, match=r"unstable .*initial.balances.*member 1.*Maya.*May"),
    ):
        research.complete(folder)
    assert research.unfinished() == [folder]
    assert not research.list_findings()


def test_empty_generator_and_unknown_focus_fail_verification(inbox: Path) -> None:
    rent_folder(inbox / "rent")

    @scenario(id="empty.story", start=september_rent_due)
    def empty() -> Steps:
        """No checks."""
        yield from ()

    with patch.object(replay, "_scenarios_in", return_value=[empty]):
        checked = research.finding("rent").verify()
    assert len(checked.issues) == 2
    assert "no assertion" in checked.issues[0].message
    assert "Unknown case" in checked.issues[1].message


def test_successful_payment_alone_does_not_check_an_outcome(inbox: Path) -> None:
    @scenario(id="rent.payment", start=september_rent_due)
    def payment() -> Steps:
        """Jo pays her share."""
        yield (
            jo.pays(maya, dollars(400), on=day("2026-09-29"), id="rent")
            .recorded_by(jo, at=instant("2026-09-29 17:00Z"))
            .focus_on(jo)
        )

    checked = verify_story(inbox, payment)
    assert checked.runs[0].passed and checked.runs[0].focus is not None
    (issue,) = checked.blockers
    assert issue.kind == "authoring" and "no assertion or rejection" in issue.message


def test_a_misplaced_action_blocks_review_even_when_a_later_check_would_pass(inbox: Path) -> None:
    @scenario(id="rent.nested", start=september_rent_due)
    def story() -> Steps:
        """Two payments could settle Jo's share while hiding an incorrect check."""
        paid = day("2026-09-29")
        at = instant("2026-09-29 17:00Z")
        first = jo.pays(maya, dollars(200), on=paid, id="first").recorded_by(jo, at=at)
        second = jo.pays(maya, dollars(200), on=paid, id="second").recorded_by(jo, at=at)
        nested = second.expect(jo.owes(dollars(999)))
        yield first.focus_on(jo).expect(nested)  # ty: ignore[invalid-argument-type]
        yield expect(jo.is_settled())

    checked = verify_story(inbox, story)
    (issue,) = checked.blockers
    assert issue.kind == "authoring" and "Expected a check" in issue.message
    with pytest.raises(ValueError, match="rent.nested, step 2"):
        checked.for_review()


def test_duplicate_ids_within_one_finding_block_completion_before_execution(inbox: Path) -> None:
    folder = rent_folder(research.start("water"))
    with (folder / "cases.py").open("a", encoding="utf8") as cases:
        cases.write("case_other = case_correct_settled_rent\n")
    with patch.object(replay, "run") as execute:
        with pytest.raises(ValueError, match="duplicate scenario"):
            research.complete(folder)
        execute.assert_not_called()
    assert not research.list_findings()
