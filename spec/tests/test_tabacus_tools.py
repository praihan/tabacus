"""Contracts between the local tools and Casebook's structured results."""

import json
from dataclasses import replace
from html import unescape
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest

from casebook import (
    Scenario,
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
from tabacus_tools import catalog, evidence, research, viewer


def _record(fields: str = "", *, story_id: str = case_correct_settled_rent.id) -> str:
    return f"""+++
areas = ["splits"]
kind = "coverage"
example = "{story_id}"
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
        yield expect(jo.is_settled())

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
    result = run(case_two_receipts_named_paint)
    fields: dict[str, Any] = {
        "event": 2,
        "member_id": jo.id,
        "group_key": "home",
        "interpretation": None,
    }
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
        ('control = { story_id = "other", event = 1, member_id = 1 }', "story ID"),
        ('control = "   "', "story ID"),
        (f'control = "{case_correct_settled_rent.id}"', "different case"),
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


def _verify_story(inbox: Path, story: Scenario) -> catalog.Verification:
    folder = _rent(inbox / "001-example")
    (folder / "finding.md").write_text(_record(story_id=story.id), encoding="utf8")
    with patch.object(catalog, "_scenarios_in", return_value=[story]):
        return catalog.verify([1])


def test_evidence_and_viewer_show_the_same_attempt_in_the_right_circle(inbox: Path) -> None:
    @scenario(
        id="example.paint",
        start={
            "home": circle("Home", members=(maya, jo)),
            "studio": circle("Studio", members=(maya, jo)),
        },
    )
    def paint() -> Steps:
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

    checked = _verify_story(inbox, paint)
    assert not checked.issues
    with patch.object(catalog, "run", side_effect=AssertionError):
        (result,) = evidence.select(checked.index.finding(1), checked.runs[1])
        circles = evidence.at_focus(result)
        fragment = viewer.render_finding(
            checked.index.finding(1),
            checked.runs[1],
            interpretations={checked.index.finding(1).example: _PAINT_NOTE},
        )
    assert circles["studio"].balances[jo].cents == 5000
    assert result.final["studio"].balances[jo].cents == 0
    assert circles["home"] is result.final["home"]
    guidance = _payload(fragment)["focus"][result.story_id]
    assert guidance["group_key"] == "home" and guidance["event"] == 2
    assert guidance["interpretation"]["question"] == _PAINT_NOTE.question
    story = evidence.capture(result)
    assert story == json.loads(json.dumps(story))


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

    verified = _verify_story(inbox, corrections)
    assert not verified.issues
    (result,) = verified.runs[1]
    point = result.focus
    assert point and point.focus_member
    fragment = viewer.render_finding(
        verified.index.finding(1), verified.runs[1], interpretations={corrections.id: _PAINT_NOTE}
    )
    assert note not in fragment
    data = _payload(fragment)
    guide = data["focus"][corrections.id]
    assert guide["event"] == evidence.event_number(result, point) == (4 if insert_trial else 3)
    assert guide["member_id"] == point.focus_member.id == jo.id
    assert point.after.balances[jo].cents == -1200
    assert point.commentary == claim
    steps = data["stories"][0]["steps"]
    assert [s["commentary"] for s in steps if s["commentary"]] == [note, claim, "Later receipt."]
    assert [s["commentary"] for s in steps if s["focus_member_id"] == jo.id] == [claim]
    assert guide["interpretation"]["question"] == _PAINT_NOTE.question


def test_review_focus_requires_a_note_for_both_example_and_control(inbox: Path) -> None:
    first, second = case_correct_settled_rent, case_correction_stops_at_next_definition
    item = replace(
        research.read_finding(_rent(inbox / "001-rent")),
        example=first.id,
        control=second.id,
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
    guidance = _payload(fragment)["focus"]
    for key, note in notes.items():
        assert guidance[key]["interpretation"]["question"] == note.question
        assert guidance[key]["interpretation"]["compare_to"] == note.compare_to


def test_unmarked_ending_has_no_interpretation() -> None:
    result = run(case_two_receipts_named_paint)
    assert _payload(viewer.render([result]))["focus"] == {}
    with pytest.raises(ValueError, match="without a review focus"):
        viewer.render([result], interpretations={result.story_id: _PAINT_NOTE})


def test_lost_research_focus_is_reported_instead_of_showing_the_ending(inbox: Path) -> None:
    checked = _verify_story(inbox, case_two_receipts_named_paint)
    assert len(checked.issues) == 1 and "needs a focus" in checked.issues[0].message
    with pytest.raises(ValueError, match="did not reach a focus"):
        evidence.at_focus(checked.runs[1][0])
    with pytest.raises(ValueError, match="needs a focus"):
        viewer.render_finding(checked.index.finding(1), checked.runs[1])


def test_publish_keeps_a_reproducible_failed_expectation_for_review(inbox: Path) -> None:
    folder = _rent(research.draft("rent"))
    (folder / "cases.py").write_text(
        f'''from casebook import Steps, expect, scenario
from scenarios.fixtures.maya_and_jo import jo
from scenarios.fixtures.september_rent_60_40 import september_rent_due

@scenario(id="{case_correct_settled_rent.id}", start=september_rent_due)
def case_unpaid() -> Steps:
    """Is Jo settled?"""
    yield expect(jo.is_settled())
''',
        encoding="utf8",
    )
    checked = research.publish(folder)
    assert checked.runs[1] == catalog.run_finding(1)
    assert not checked.runs[1][0].passed
    assert checked.issues[0].kind == "failure"
    assert "400" in checked.issues[0].message
    item = checked.index.finding(1)
    fragment = viewer.render_finding(item, checked.runs[1])
    payload = _payload(fragment)
    assert not payload["stories"][0]["passed"]
    assert payload["focus"] == {}


def test_unstable_display_names_block_publication(inbox: Path) -> None:
    draft = _rent(research.draft("rent"))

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
            catalog, "_scenarios_in", side_effect=[declaration("Maya"), declaration("May")]
        ),
        pytest.raises(ValueError, match="two replays differ"),
    ):
        research.publish(draft)
    assert draft.exists() and not research.read_index().findings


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


def test_publish_assigns_numbers_when_ready_and_does_not_reuse_retired_ids(inbox: Path) -> None:
    later = _rent(research.draft("rent"))
    first = _rent(research.draft("bills"))
    assert not research.read_index().findings
    checked = research.publish(first)
    assert checked.index.finding(1).path == inbox / "001-bills" / "finding.md"
    assert checked.repeated == (1,) and not checked.issues
    assert not first.exists()
    (inbox / "001-bills").rename(inbox.parent / "001-bills")

    checked = research.publish(later)
    assert list(checked.index.findings) == [2]
    assert checked.index.finding(2).path == inbox / "002-rent" / "finding.md"
    assert (inbox.parent / "last-number").read_text().strip() == "2"
    assert not any((inbox.parent / "scratch" / "drafts").iterdir())


def test_only_drafts_can_be_published(inbox: Path) -> None:
    with pytest.raises(ValueError, match="slug"):
        research.draft("../rent")
    with pytest.raises(ValueError, match="research.draft"):
        research.publish(_rent(inbox / "001-rent"))


@pytest.mark.parametrize(
    ("source", "error"),
    [
        ("", "no case_"),
        (
            "from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint",
            "Unknown case",
        ),
    ],
)
def test_rejected_draft_can_be_corrected_before_publication(
    inbox: Path, source: str, error: str
) -> None:
    folder = _rent(research.draft("rent"))
    (folder / "cases.py").write_text(source, encoding="utf8")
    with pytest.raises(ValueError, match=error):
        research.publish(folder)
    assert not inbox.exists() and not (inbox.parent / "last-number").exists()
    assert not research.publish(_rent(folder)).issues


def test_duplicate_ids_block_publication_before_execution(inbox: Path) -> None:
    _rent(inbox / "001-rent")
    folder = _rent(research.draft("water"))
    with patch.object(catalog, "run") as execute:
        with pytest.raises(ValueError, match="duplicate scenario"):
            research.publish(folder)
        execute.assert_not_called()
    assert list(research.read_index().findings) == [1]


def test_extension_stays_private_and_preserves_review_notes(inbox: Path) -> None:
    live = _rent(inbox / "008-rent")
    (live / "notes.md").write_text("Review", encoding="utf8")
    draft = research.draft(8)
    (draft / "cases.py").write_text("invalid python", encoding="utf8")
    with pytest.raises(SyntaxError):
        research.publish(draft)
    assert catalog.run_finding(8) == [run(case_correct_settled_rent)]
    _rent(draft, 'priority = "routine"')
    assert research.read_index().finding(8).priority == "normal"
    checked = research.publish(draft)
    assert checked.index.finding(8).priority == "routine"
    assert (live / "notes.md").read_text() == "Review"
    assert not draft.parent.exists()


def test_extension_cannot_overwrite_newer_review_or_revive_retired_evidence(inbox: Path) -> None:
    live = _rent(inbox / "008-rent")
    draft = research.draft(8)
    (live / "notes.md").write_text("New review", encoding="utf8")
    with pytest.raises(ValueError, match="changed or retired"):
        research.publish(draft)
    assert (live / "notes.md").read_text() == "New review"

    live.rename(inbox.parent / live.name)
    with pytest.raises(ValueError, match="changed or retired"):
        research.publish(draft)
    assert not research.read_index().findings
    assert draft.is_dir()


def test_interrupted_extension_restores_the_previous_finding(
    inbox: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    live = _rent(inbox / "001-rent")
    draft = _rent(research.draft(1), 'priority = "routine"')
    rename = Path.rename

    def interrupt(path: Path, target: Path) -> Path:
        if path == draft:
            raise KeyboardInterrupt
        return rename(path, target)

    with monkeypatch.context() as context:
        context.setattr(Path, "rename", interrupt)
        with pytest.raises(KeyboardInterrupt):
            research.publish(draft)
    assert research.read_finding(live).priority == "normal"
    assert research.publish(draft).index.finding(1).priority == "routine"


def test_abrupt_stop_during_publication_never_silently_hides_a_finding(inbox: Path) -> None:
    live = _rent(inbox / "001-rent")
    live.rename(live.with_suffix(".previous"))
    with pytest.raises(ValueError, match="Restore .*001-rent.previous to 001-rent"):
        research.read_index()
    _rent(live)
    with pytest.raises(ValueError, match="leftover backup"):
        research.read_index()


def test_invalid_last_number_blocks_reuse(inbox: Path) -> None:
    (inbox.parent / "last-number").write_text("unknown", encoding="ascii")
    with pytest.raises(ValueError, match="last issued"):
        research.read_index()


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

    checked = _verify_story(inbox, rejected)
    assert not checked.issues
    point = checked.runs[1][0].focus
    assert point and point.passed and isinstance(point.observation, Rejected)
    assert point.before is point.after and not point.after.payments
    assert "positive" in point.observation.reason


def test_search_distinguishes_empty_from_negative_and_records_a_sample_seed() -> None:
    from exploration.experiments import bank_outcomes, full_payment_grid

    empty = json.loads(bank_outcomes.search(5, 2).line())
    assert empty["status"] == "empty" and empty["measures"]["groups"] == 100
    assert empty["measures"][empty["denominator"]] == 0
    sampled = json.loads(full_payment_grid.search(5, 3, sample=4).line())
    assert sampled["status"] == "measured" and sampled["bounds"]["seed"]
    assert sampled["measures"]["transfers"] > 0 and sampled["measures"]["changes"] == 0
