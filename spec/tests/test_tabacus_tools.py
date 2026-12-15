"""Contracts between the local tools and Casebook's structured results."""

import json
from dataclasses import replace
from html import unescape
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest

from casebook import Scenario, Steps, expect, scenario
from casebook.execution import run
from scenarios.fixtures.maya_and_jo import jo
from scenarios.fixtures.september_rent_60_40 import september_rent_due
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint
from scenarios.splits.test_corrections import (
    case_correct_settled_rent,
    case_correction_stops_at_next_definition,
)
from tabacus_tools import catalog, report, research, session, viewer


def _record(fields: str = "", *, story_id: str = case_correct_settled_rent.id) -> str:
    return f"""+++
areas = ["splits"]
kind = "coverage"
example = {{ story_id = "{story_id}" }}
{fields}
+++

# Rent

Jo paid the rent.

## Rule
A correction preserves payments.
## Comparison
Only the shares change.
## Limit
One Circle.
## Takeaway
Check Jo’s balance.
"""


def _rent(folder: Path, fields: str = "") -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "finding.md").write_text(_record(fields), encoding="utf-8")
    (folder / "cases.py").write_text(
        "from scenarios.splits.test_corrections import case_correct_settled_rent\n",
        encoding="utf-8",
    )
    return folder


def test_review_reads_metadata_only_and_replays_only_the_live_inbox(inbox: Path) -> None:
    item = _rent(inbox / "001-rent", 'priority = "routine"')
    cases = item / "cases.py"
    cases.write_text('raise AssertionError("Executed evidence")', encoding="utf-8")
    research.validate_records()
    index = research.read_index()
    assert index.review_brief() == "001 routine coverage splits | Rent\n    Check Jo’s balance."
    assert research.case_files(priority="routine") == {1: cases}

    item.rename(inbox.parent / item.name)
    assert not research.read_index().review_brief()
    assert not catalog.run_open()
    with pytest.raises(ValueError, match="Unknown item 001"):
        catalog.run_finding(1)


def test_replay_unpublished_evidence_without_adding_it_to_the_inbox(inbox: Path) -> None:
    draft = research.read_finding(_rent(inbox.parent / "001-draft"))
    assert catalog.run_finding(draft) == [run(case_correct_settled_rent)]
    assert not research.read_index().findings


def test_changing_priority_preserves_the_finding_and_open_replay(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(research, "ROOT", tmp_path)
    folder = _rent(tmp_path / "findings" / "004-rent")
    cases = folder / "cases.py"
    record = folder / "finding.md"
    assert research.case_files(priority="normal") == {4: cases}
    assert not research.case_files(priority="routine")

    record.write_text(_record('priority = "routine"'), encoding="utf-8")
    assert research.case_files(priority="routine") == {4: cases}
    assert not research.case_files(priority="normal")
    assert catalog.run_open() == catalog.run_finding(4) == [run(case_correct_settled_rent)]


def test_filtered_lookup_still_checks_all_priorities(inbox: Path) -> None:
    _rent(inbox / "003-rent", 'priority = "rotuine"')
    with pytest.raises(ValueError, match="finding.md: priority"):
        research.case_files(priority="normal")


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


def _payload(fragment: str) -> dict[str, Any]:
    data = fragment.split('<template id="evidence">', 1)[1].split("</template>", 1)[0]
    return json.loads(unescape(data))


def test_render_preserves_a_failed_check_and_keeps_the_title_inert() -> None:
    @scenario(id="test.unpaid", start=september_rent_due)
    def unpaid() -> Steps:
        """Is Jo settled?"""
        yield expect(jo).is_settled()

    result = run(unpaid)
    title = "Rent </template> & <!-- evidence -->"
    fragment = viewer.render([result], title=title)
    assert title not in fragment
    payload = _payload(fragment)
    assert payload["title"] == title
    assert payload["focus"] == {}
    (story,) = payload["stories"]
    assert not story["passed"]
    failed = story["steps"][-1]
    assert failed["before"] == failed["after"]
    snapshot = story["states"][failed["after"]]
    assert snapshot["balances"][str(jo.id)] == -40_000
    assert failed["observation"] == {"kind": "Comparison", "expected": 0, "actual": -40_000}


_PAINT_NOTE = viewer.Interpretation(
    question="Why does Jo owe less at Home?",
    explanation="The paint charge fell from $20 to $12.",
    takeaway="The Studio receipt has the same name and stays at $50.",
)


def test_custom_focus_rejects_an_explicit_null_interpretation() -> None:
    result = run(case_correct_settled_rent)
    fields: dict[str, Any] = {"event": 4, "member_id": jo.id, "interpretation": None}
    with pytest.raises(TypeError, match="needs an interpretation"):
        viewer.render([result], focus={result.story_id: viewer.Focus(**fields)})


def test_focus_counts_only_actions_in_the_selected_circle() -> None:
    result = run(case_two_receipts_named_paint)
    home = viewer.Focus(group_key="home", member_id=jo.id, event=2, interpretation=_PAINT_NOTE)
    studio = replace(home, group_key="studio")

    viewer.render([result], focus={result.story_id: home})
    with pytest.raises(ValueError, match="no event 2"):
        viewer.render([result], focus={result.story_id: studio})


def test_live_metadata_is_valid_without_executing_research() -> None:
    with patch.object(catalog, "run_path", side_effect=AssertionError):
        research.validate_records()


@pytest.fixture
def inbox(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(research, "ROOT", tmp_path)
    return tmp_path / "findings"


@pytest.mark.parametrize(
    ("invalid", "error"),
    [
        ('priorty = "routine"', "unknown fields"),
        ('related_decisions = ["D999"]', "unknown fields"),
        ('status = "open"', "unknown fields"),
        ('folded_into = "settlement.rent"', "unknown fields"),
        ('expectation_source = "author"', "sections"),
        ('control = { story_id = "other", event = 0, member_id = 1 }', "positive event"),
        ('control = { story_id = "other", event = 1 }', "integer member_id"),
        ('resume = "Who should pay?"', "unknown fields"),
    ],
)
def test_inbox_rejects_malformed_records(inbox: Path, invalid: str, error: str) -> None:
    _rent(inbox / "001-rent", invalid)
    with pytest.raises(ValueError, match=f"finding.md: .*{error}"):
        research.read_index()


def test_unnumbered_and_duplicate_folders_are_visible_errors(inbox: Path) -> None:
    _rent(inbox / "001-rent")
    other = _rent(inbox / "draft")
    with pytest.raises(ValueError, match="expected a folder"):
        research.read_index()
    other.rename(inbox / "001-bills")
    with pytest.raises(ValueError, match="duplicate inbox"):
        research.read_index()


def test_review_groups_normal_evidence_before_routine_checks(inbox: Path) -> None:
    _rent(inbox / "003-water")
    _rent(inbox / "002-bills", 'priority = "routine"')
    _rent(inbox / "001-rent")
    index = research.read_index()
    assert [f.number for f in index.inbox()] == [1, 3]
    assert [f.number for f in index.inbox(routine=True)] == [1, 3, 2]
    assert "002 routine" not in index.review_brief()
    assert "002 routine" in index.brief()
    assert index.review_brief(routine=True).count("Check Jo’s balance.") == 3
    assert index.next_number == 4
    with patch.object(catalog, "run") as execute:
        with pytest.raises(ValueError, match="duplicate scenario"):
            catalog.run_open()
        execute.assert_not_called()


def test_digest_and_viewer_show_the_same_attempt_in_the_right_circle(inbox: Path) -> None:
    folder = _rent(inbox / "001-paint")
    record = _record(story_id=case_two_receipts_named_paint.id)
    (folder / "finding.md").write_text(
        record.replace(" }", ', group_key = "home", event = 2, member_id = 2 }'), encoding="utf8"
    )
    (folder / "cases.py").write_text(
        "from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint\n",
        encoding="utf8",
    )
    checked = catalog.verify([1])
    assert not checked.issues
    with patch.object(catalog, "run", side_effect=AssertionError):
        digest = report.build(checked)
        fragment = viewer.render_finding(
            checked.index.finding(1),
            checked.runs[1],
            interpretations={case_two_receipts_named_paint.id: _PAINT_NOTE},
        )
    assert digest["schema_version"] == 2
    assert {"status", "related_decisions"}.isdisjoint(digest["highlights"][0])
    example = digest["highlights"][0]["example"]
    assert (example["group_key"], example["event"]) == ("home", 2)
    assert example["other_circles"]["studio"]["balances_cents"][str(jo.id)] == 5000
    assert example["balances_cents"] == {
        str(m.id): v.cents for m, v in checked.runs[1][0].final["home"].balances.items()
    }
    focus = _payload(fragment)["focus"][example["story_id"]]
    assert focus["group_key"] == "home" and focus["event"] == 2
    assert focus["interpretation"]["question"] == _PAINT_NOTE.question
    assert digest == json.loads(json.dumps(digest))


def test_review_focus_requires_a_note_for_both_example_and_control(inbox: Path) -> None:
    first, second = case_correct_settled_rent, case_correction_stops_at_next_definition
    item = replace(
        research.read_finding(_rent(inbox / "001-rent")),
        example=research.Point(first.id, event=4, member_id=jo.id),
        control=research.Point(second.id, event=6, member_id=jo.id),
    )
    runs = [run(second), run(first)]
    example = viewer.Interpretation(
        question="Why does Jo owe another $100?",
        explanation="Her share rose to $500 and her $400 payment still counts.",
        takeaway="The correction reopened September.",
        compare_to=second.id,
    )
    control = viewer.Interpretation(
        question="Why does Jo owe $850?",
        explanation="The $100 for September adds to the $750 due for October.",
        takeaway="October keeps its own agreement.",
        compare_to=first.id,
    )
    with pytest.raises(ValueError, match="Missing interpretation for .* at event 4"):
        viewer.render_finding(item, runs)
    with pytest.raises(ValueError, match="Missing interpretation for .* at event 6"):
        viewer.render_finding(item, runs, interpretations={first.id: example})

    notes = {second.id: control, first.id: example}
    fragment = viewer.render_finding(item, runs, interpretations=notes)
    focus = _payload(fragment)["focus"]
    for key, note in notes.items():
        assert focus[key]["interpretation"]["question"] == note.question
        assert focus[key]["interpretation"]["compare_to"] == note.compare_to


def test_unmarked_ending_has_no_interpretation(inbox: Path) -> None:
    item = research.read_finding(_rent(inbox / "001-rent"))
    runs = [run(case_correct_settled_rent)]
    fragment = viewer.render_finding(item, runs)
    assert _payload(fragment)["focus"] == {}
    with pytest.raises(ValueError, match="without a review focus"):
        viewer.render_finding(item, runs, interpretations={item.example.story_id: _PAINT_NOTE})


def test_failed_expectation_is_evidence_and_never_a_successful_highlight(inbox: Path) -> None:
    folder = _rent(inbox / "001-rent")
    (folder / "cases.py").write_text(
        f'''from casebook import Steps, expect, scenario
from scenarios.fixtures.maya_and_jo import jo
from scenarios.fixtures.september_rent_60_40 import september_rent_due

@scenario(id="{case_correct_settled_rent.id}", start=september_rent_due)
def case_unpaid() -> Steps:
    """Is Jo settled?"""
    yield expect(jo).is_settled()
''',
        encoding="utf8",
    )
    checked = catalog.verify([1])
    assert not checked.runs[1][0].passed
    assert checked.issues[0].kind == "failure"
    assert "400" in checked.issues[0].message
    item = replace(
        checked.index.finding(1),
        example=research.Point(case_correct_settled_rent.id, event=4, member_id=jo.id),
    )
    fragment = viewer.render_finding(item, checked.runs[1])
    payload = _payload(fragment)
    assert not payload["stories"][0]["passed"]
    assert payload["focus"] == {}
    digest = report.build(checked)
    assert not digest["highlights"]
    assert digest["review_first"] == 1
    assert report.text(digest).startswith("Verification needs attention")


def test_unstable_second_declaration_is_reported_even_for_display_only_changes(inbox: Path) -> None:
    from casebook import circle, member

    _rent(inbox / "001-rent")

    def declaration(name: str) -> list[Scenario]:
        person = member(name, id=1)

        @scenario(id=case_correct_settled_rent.id, start=circle("Home", members=[person, jo]))
        def case_person() -> Steps:
            """Everyone starts settled."""
            yield expect(person).is_settled()

        return [case_person]

    with patch.object(
        catalog, "_scenarios_in", side_effect=[declaration("Maya"), declaration("May")]
    ):
        checked = catalog.verify([1])
    assert [i.kind for i in checked.issues] == ["unstable"]


def test_empty_generator_and_unknown_focus_cannot_be_published_as_verified(inbox: Path) -> None:
    _rent(inbox / "001-rent")

    @scenario(id="empty.story", start=september_rent_due)
    def empty() -> Steps:
        """No checks."""
        yield from ()

    with patch.object(catalog, "_scenarios_in", return_value=[empty]):
        checked = catalog.verify([1])
    assert len(checked.issues) == 2
    assert "no assertion" in checked.issues[0].message
    assert "Unknown case" in checked.issues[1].message
    assert not report.build(checked)["highlights"]


def test_resume_after_publication_is_idempotent(inbox: Path) -> None:
    run_session = session.start("morning", minutes=120, revision="abc")
    run_session.begin("What changes after a correction?")
    run_session.checkpoint("Two dates checked")
    draft = run_session.prepare("rent")
    _rent(draft)
    assert not research.read_index().findings
    # Simulate losing the process between the folder rename and the next checkpoint.
    with (
        patch.object(session, "_save", side_effect=OSError("interruption")),
        pytest.raises(OSError),
    ):
        run_session.complete("new", "A changed balance.")
    again = session.resume("morning")
    assert again.deadline == run_session.deadline
    assert again.pending and again.pending.bound == "Two dates checked"
    assert again.prepare("rent") == inbox / "001-rent"
    again.complete("new", "A changed balance.")
    assert len(again.attempts) == 1 and list(research.read_index().findings) == [1]
    assert (inbox.parent / "last-number").read_text().strip() == "1"
    digest = again.finish()
    assert digest["changed"] == [1]
    with patch.object(catalog, "verify", side_effect=AssertionError):
        assert session.resume("morning").finish() == digest
    with pytest.raises(ValueError, match="finished"):
        again.begin("Try another?")


def test_retiring_the_last_finding_never_reuses_its_number(inbox: Path) -> None:
    first = session.start("first", minutes=30, revision="abc")
    first.begin("Who owes rent?")
    _rent(first.prepare("rent"))
    first.complete("new", "Jo owes rent.")
    digest = first.finish()
    (inbox / "001-rent").rename(inbox.parent / "001-rent")
    assert research.read_index().next_number == 2
    assert session.resume("first").finish() == digest

    second = session.start("second", minutes=30, revision="abc")
    second.begin("Who owes water?")
    assert second.prepare("water").name == "002-water"


def test_invalid_last_number_blocks_reuse(inbox: Path) -> None:
    (inbox.parent / "last-number").write_text("unknown", encoding="ascii")
    with pytest.raises(ValueError, match="last issued"):
        research.read_index()


def test_rotation_and_empty_search_are_explicit(inbox: Path) -> None:
    investigation = session.start("evening", revision="abc")
    for goal, outcome in zip(session.GOALS, ("duplicate", "blocked", "empty"), strict=True):
        assert investigation.next_goal == goal
        investigation.begin("Any change?")
        with pytest.raises(ValueError, match="pending"):
            investigation.finish()
        investigation.complete(outcome, "No eligible comparisons.")
    assert investigation.next_goal == "member"
    with pytest.raises(ValueError, match="boundary"):
        investigation.finish()
    digest = investigation.finish(boundary="No eligible schedules in 100 groups. Inconclusive.")
    assert not digest["highlights"] and "Inconclusive" in report.text(digest)
    assert digest["outcomes"] == {"duplicate": 1, "blocked": 1, "empty": 1}


def test_expired_session_can_finish_without_extending_deadline(inbox: Path) -> None:
    investigation = session.start("late", revision="abc")
    investigation.deadline = "2000-01-01T00:00:00+00:00"
    with pytest.raises(ValueError, match="Deadline"):
        investigation.begin("More?")
    assert investigation.finish(boundary="No completed bound.")["review_first"] is None


def test_expected_rejection_is_a_passing_uncommitted_event(inbox: Path) -> None:
    folder = _rent(inbox / "001-transfer")
    record = _record(story_id="payments.nonpositive_amount_rejected")
    (folder / "finding.md").write_text(
        record.replace(" }", ", event = 2, member_id = 2 }"), encoding="utf8"
    )
    (folder / "cases.py").write_text(
        "from scenarios.payments.test_rejections import case_nonpositive_payment\n", encoding="utf8"
    )
    checked = catalog.verify([1])
    assert not checked.issues
    point = report.build(checked)["highlights"][0]["example"]
    assert point["observation"] == "Rejected" and point["passed"]
    assert not point["committed"] and not point["payments"]
    assert "positive" in point["reason"]


def test_resume_skips_finished_runs_and_reports_partial_bounds(inbox: Path) -> None:
    folder = _rent(inbox / "001-rent")
    session.start("morning", revision="abc")
    other = session.start("noon", revision="abc")
    other.finish(boundary="No usable comparison.")
    current = session.resume()
    assert current.name == "morning"
    for _ in range(2):
        current.begin("A different boundary?")
        assert current.prepare(1) == folder
        current.complete("extended", "One comparison.")
    current.begin("Does the boundary persist for a larger group?")
    current.checkpoint("Complete to four members.")
    current.complete("partial", "Five members still untested.")
    digest = current.finish()
    assert digest["changed"] == [1]
    assert digest["incomplete"][0]["bound"] == "Complete to four members."
    assert "Five members still untested" in report.text(digest)
    with pytest.raises(ValueError, match="No unfinished"):
        session.resume()


def test_search_distinguishes_empty_from_negative_and_records_a_sample_seed() -> None:
    from exploration.experiments import bank_outcomes, full_payment_grid

    empty = json.loads(bank_outcomes.search(5, 2).line())
    assert empty["status"] == "empty" and empty["measures"]["groups"] == 100
    assert empty["measures"][empty["denominator"]] == 0
    sampled = json.loads(full_payment_grid.search(5, 3, sample=4).line())
    assert sampled["status"] == "measured" and sampled["bounds"]["seed"]
    assert sampled["measures"]["transfers"] > 0 and sampled["measures"]["changes"] == 0
