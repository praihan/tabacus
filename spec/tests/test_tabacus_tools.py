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
from casebook.declaration.expectations import Rejects
from casebook.declaration.vocabulary import CorrectTerms
from casebook.execution import run
from casebook.results import Rejected
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import september_rent_due
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint
from scenarios.splits.test_corrections import (
    case_correct_settled_rent,
    case_correction_stops_at_next_definition,
    case_rejected_edit_preserves_settlement,
)
from tabacus_tools import replay, research, viewer


def _record(
    fields: str = "", *, story_id: str = case_correct_settled_rent.id, kind: str = "coverage"
) -> str:
    return f"""+++
kind = "{kind}"
example = "{story_id}"
{fields}
+++

# Rent

Jo’s payment still counts
after the correction.
"""


def _rent(folder: Path, fields: str = "", *, kind: str = "coverage") -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "finding.md").write_text(_record(fields, kind=kind), encoding="utf-8")
    (folder / "cases.py").write_text(
        "from scenarios.splits.test_corrections import case_correct_settled_rent\n",
        encoding="utf-8",
    )
    return folder


def test_discovery_reads_only_active_records_without_executing_them(inbox: Path) -> None:
    item = _rent(inbox / "001-rent")
    cases = item / "cases.py"
    cases.write_text('raise AssertionError("Executed evidence")', encoding="utf-8")
    assert (
        research.brief() == "001 · Coverage\nRent\nJo’s payment still counts after the correction."
    )
    assert research.finding(1).cases == cases

    item.rename(inbox.parent / item.name)
    assert not research.brief()
    assert not research.verify_all()
    with pytest.raises(ValueError, match="Unknown item 001"):
        research.finding(1)


def test_moved_finding_can_replay_verify_and_render_without_an_inbox(inbox: Path) -> None:
    moved = _rent(inbox.parent / "elsewhere" / "008-rent")
    (inbox.parent / "last-number").write_text("invalid", encoding="ascii")
    with patch.object(research, "_folders", side_effect=AssertionError("read other findings")):
        item = research.read_finding(moved)
        assert item.replay() == [run(case_correct_settled_rent)]
        checked = item.verify()
        assert not checked.issues
        assert item.for_review(checked.runs) == checked.runs
        fragment = viewer.render_finding(
            item, checked.runs, interpretations={item.example: _PAINT_NOTE}
        )
        assert _payload(fragment)["source"] == "008"


def test_one_finding_is_independent_of_bad_metadata_and_declarations(inbox: Path) -> None:
    invalid = _rent(inbox / "001-broken", kind="invalid")
    (invalid / "cases.py").write_text("invalid python", encoding="utf8")
    _rent(inbox / "008-rent")
    with pytest.raises(ValueError, match="finding.md: kind"):
        research.list_findings()

    with patch.object(replay, "run", wraps=run) as execute:
        (issue,) = research.verify_all()
        assert issue.number == 1 and "kind" in issue.message
        assert execute.call_count == 2

    item = research.finding(8)
    with patch.object(replay, "run_path", wraps=replay.run_path) as load:
        assert not item.verify().issues
        assert [call.args[0] for call in load.call_args_list] == [str(item.cases)] * 2
    extension = _rent(research.start(8), kind="surprise")
    assert research.complete(extension).finding.kind == "surprise"
    assert research.complete(_rent(research.start("bills"))).finding.number == 9


def test_verify_all_reloads_each_file_twice_and_isolates_broken_stories(inbox: Path) -> None:
    first = _rent(inbox / "001-rent")
    other = _rent(inbox / "002-other")
    with patch.object(replay, "run_path", wraps=replay.run_path) as load:
        assert not research.verify_all()
        assert [call.args[0] for call in load.call_args_list] == [
            str(path / "cases.py") for path in (first, first, other, other)
        ]

    (first / "cases.py").write_text("invalid python", encoding="utf8")
    with patch.object(replay, "run", wraps=run) as execute:
        (issue,) = research.verify_all()
        assert issue.number == 1 and "SyntaxError" in issue.message
        assert execute.call_count == 2


def test_accepted_ids_remain_unique_across_files(inbox: Path) -> None:
    for name in ("test_first.py", "test_second.py"):
        (inbox.parent / name).write_text(
            "from scenarios.splits.test_corrections import case_correct_settled_rent\n",
            encoding="utf8",
        )
    with (
        patch.object(replay, "_SCENARIOS", inbox.parent),
        pytest.raises(ValueError, match="duplicate scenario"),
    ):
        replay.accepted()


def test_accepted_comparison_follows_requested_order() -> None:
    first, second = case_correction_stops_at_next_definition, case_correct_settled_rent
    assert replay.run_scenarios(first.id, second.id) == [run(first), run(second)]


def test_invalid_selection_fails_before_any_scenario_runs() -> None:
    known = case_correct_settled_rent.id
    with patch.object(replay, "run") as execute:
        with pytest.raises(ValueError, match="Unknown"):
            replay.run_scenarios(known, "unknown.id")
        with pytest.raises(ValueError, match="distinct"):
            replay.run_scenarios(known, known)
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
    with pytest.raises(ValueError, match="no member 99"):
        viewer.render([result], focus={result.story_id: replace(home, member_id=99)})
    with pytest.raises(ValueError, match="no Circle"):
        viewer.render([result], focus={result.story_id: replace(home, group_key="unknown")})


def test_live_metadata_is_valid_without_executing_research() -> None:
    with patch.object(replay, "run_path", side_effect=AssertionError):
        research.list_findings()


@pytest.fixture
def inbox(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(research, "ROOT", tmp_path)
    return tmp_path / "findings"


@pytest.mark.parametrize(
    ("invalid", "error"),
    [
        ('priority = "routine"', "unknown fields"),
        ('areas = ["splits"]', "unknown fields"),
        ('related_decisions = ["D999"]', "unknown fields"),
        ('status = "open"', "unknown fields"),
        ('folded_into = "settlement.rent"', "unknown fields"),
        ('expectation_source = "author"', "unknown fields"),
        ('control = { story_id = "other", event = 1, member_id = 1 }', "story ID"),
        ('control = "   "', "story ID"),
        (f'control = "{case_correct_settled_rent.id}"', "different case"),
        ('resume = "Who should pay?"', "unknown fields"),
    ],
)
def test_inbox_rejects_malformed_records(inbox: Path, invalid: str, error: str) -> None:
    _rent(inbox / "001-rent", invalid)
    with pytest.raises(ValueError, match=f"finding.md: .*{error}"):
        research.list_findings()


def test_unnumbered_and_duplicate_folders_are_visible_errors(inbox: Path) -> None:
    _rent(inbox / "001-rent")
    other = _rent(inbox / "draft")
    with pytest.raises(ValueError, match="expected a folder"):
        research.list_findings()
    other.rename(inbox / "001-bills")
    with pytest.raises(ValueError, match="duplicate inbox"):
        research.finding(1)
    with pytest.raises(ValueError, match="duplicate inbox"):
        research.list_findings()


def test_shared_brief_includes_every_kind_in_numeric_order(inbox: Path) -> None:
    _rent(inbox / "1000-water", kind="contradiction")
    _rent(inbox / "009-bills", kind="ambiguity")
    _rent(inbox / "008-tickets", kind="surprise")
    _rent(inbox / "003-rent", kind="coverage")
    assert [f.number for f in research.list_findings()] == [3, 8, 9, 1000]
    entries = research.brief().split("\n\n")
    assert [entry.splitlines()[0] for entry in entries] == [
        "003 · Coverage",
        "008 · Surprise",
        "009 · Ambiguity",
        "1000 · Contradiction",
    ]


@pytest.mark.parametrize(
    "body",
    [
        "",
        "A second paragraph.\n\n## A useful contrast\n\n| A | B |\n|---|---|\n| 1 | 2 |",
        "## Limit\n\nOne Circle.\n\n## Rule\n\nA correction preserves payments.",
    ],
)
def test_only_the_opening_paragraph_enters_the_brief(inbox: Path, body: str) -> None:
    folder = _rent(inbox / "001-rent")
    (folder / "finding.md").write_text(_record() + "\n" + body, encoding="utf8")
    item = research.finding(1)
    assert item.summary == "Jo’s payment still counts after the correction."
    assert research.brief().splitlines() == ["001 · Coverage", "Rent", item.summary]


@pytest.mark.parametrize(
    ("body", "error"),
    [
        ("Rent\n\nJo paid.", "title"),
        ("#  \n\nJo paid.", "title"),
        ("# Rent\n\n", "opening summary"),
        ("# Rent\n\n## Story\n\nJo paid.", "opening summary"),
    ],
)
def test_a_title_and_opening_summary_are_required(inbox: Path, body: str, error: str) -> None:
    folder = _rent(inbox / "001-rent")
    header = _record().partition("# Rent")[0]
    (folder / "finding.md").write_text(header + body, encoding="utf8")
    with pytest.raises(ValueError, match=error):
        research.read_finding(folder)


@pytest.mark.parametrize("missing", ["kind", "example"])
def test_required_fields_cannot_be_omitted(inbox: Path, missing: str) -> None:
    folder = _rent(inbox / "001-rent")
    lines = [line for line in _record().splitlines() if not line.startswith(f"{missing} =")]
    (folder / "finding.md").write_text("\n".join(lines), encoding="utf8")
    with pytest.raises(ValueError, match=missing):
        research.finding(1)


def _verify_story(inbox: Path, story: Scenario) -> research.Verification:
    folder = _rent(inbox / "001-example")
    (folder / "finding.md").write_text(_record(story_id=story.id), encoding="utf8")
    with patch.object(replay, "_scenarios_in", return_value=[story]):
        return research.finding(1).verify()


def test_casebook_and_viewer_show_the_same_attempt_in_the_right_circle(inbox: Path) -> None:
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
    with patch.object(replay, "run", side_effect=AssertionError):
        (result,) = checked.finding.for_review(checked.runs)
        circles = result.at_focus()
        fragment = viewer.render_finding(
            checked.finding,
            checked.runs,
            interpretations={checked.finding.example: _PAINT_NOTE},
        )
    assert circles["studio"].balances[jo].cents == 5000
    assert result.final["studio"].balances[jo].cents == 0
    assert circles["home"] is result.final["home"]
    guidance = _payload(fragment)["focus"][result.story_id]
    assert guidance["group_key"] == "home" and guidance["event"] == 2
    assert guidance["interpretation"]["question"] == _PAINT_NOTE.question
    (story,) = _payload(fragment)["stories"]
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

    verified = _verify_story(inbox, corrections)
    assert not verified.issues
    (result,) = verified.runs
    point = result.focus
    assert point and point.focus_member
    fragment = viewer.render_finding(
        verified.finding, verified.runs, interpretations={corrections.id: _PAINT_NOTE}
    )
    assert note not in fragment
    data = _payload(fragment)
    guide = data["focus"][corrections.id]
    assert guide["event"] == (4 if insert_trial else 3)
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
    with patch.object(viewer.Focus, "_validate_position", side_effect=AssertionError("recounted")):
        fragment = viewer.render_finding(item, runs, interpretations=notes)
    with pytest.raises(ValueError, match="different case"):
        viewer.render_finding(
            item, runs, interpretations={**notes, first.id: replace(example, compare_to="missing")}
        )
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
        checked.runs[0].at_focus()
    with pytest.raises(ValueError, match="needs a focus"):
        viewer.render_finding(checked.finding, checked.runs)


def test_completion_keeps_a_reproducible_failed_expectation_for_review(inbox: Path) -> None:
    folder = _rent(research.start("rent"))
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
    checked = research.complete(folder)
    assert checked.runs == research.finding(1).replay()
    assert (
        checked.finding.for_review([run(case_two_receipts_named_paint), *checked.runs])
        == checked.runs
    )
    assert not checked.runs[0].passed
    assert checked.issues[0].number == checked.finding.number == 1
    assert research.verify_all() == checked.issues
    assert checked.issues[0].kind == "failure"
    assert "400" in checked.issues[0].message
    item = checked.finding
    fragment = viewer.render_finding(item, checked.runs)
    payload = _payload(fragment)
    assert not payload["stories"][0]["passed"]
    assert payload["focus"] == {}


def test_a_failure_only_on_the_second_replay_is_explained(inbox: Path) -> None:
    item = research.read_finding(_rent(inbox / "001-rent"))

    @scenario(id=item.example, start=september_rent_due)
    def unpaid() -> Steps:
        """Jo hasn't paid."""
        yield expect(jo.is_settled())

    with patch.object(replay, "_scenarios_in", side_effect=[[case_correct_settled_rent], [unpaid]]):
        checked = item.verify()

    assert checked.runs[0].passed
    assert [issue.kind for issue in checked.issues] == ["unstable", "failure"]
    assert "400" in checked.issues[1].message


def test_verification_explains_the_first_changed_step_without_rendering(inbox: Path) -> None:
    result = run(case_correct_settled_rent)
    point = result.focus
    assert point is not None
    steps = tuple(
        replace(step, commentary="Different explanation") if step is point else step
        for step in result.steps
    )
    changed = replace(result, steps=steps)
    folder = _rent(research.start("rent"))
    with (
        patch.object(replay, "run_file", side_effect=[[result], [changed]]),
        patch("tabacus_tools.viewer._render.capture", side_effect=AssertionError("rendered")),
        pytest.raises(ValueError, match="unstable") as error,
    ):
        research.complete(folder)
    assert str(error.value) == (
        f"unstable · {result.story_id} · scenario step {point.location.number} — commentary changed."
    )
    assert research.unfinished() == [folder]


def test_replay_checks_names_even_on_rejected_nonmember_splits() -> None:
    result = run(case_rejected_edit_preserves_settlement)
    point = result.focus
    assert point is not None and isinstance(point.observation, Rejected)
    trial = point.step
    assert isinstance(trial, Rejects)
    edit = trial.attempt.action
    assert isinstance(edit, CorrectTerms)
    weights = frozendict(
        (member("Visitor", id=person.id) if person.id == 99 else person, weight)
        for person, weight in edit.weights.items()
    )
    attempt = replace(trial.attempt, action=replace(edit, weights=weights))
    changed = replace(point, step=replace(trial, attempt=attempt))
    second = replace(result, steps=tuple(changed if s is point else s for s in result.steps))
    assert result == second  # Member identity uses the ID.
    difference = replay.first_difference([result], [second])
    assert difference is not None
    assert "member 99" in difference and "Guest" in difference and "Visitor" in difference


def test_replay_checks_circle_order_and_names_the_changed_circle() -> None:
    result = run(case_two_receipts_named_paint)
    reversed_groups = frozendict(reversed(tuple(result.initial.items())))
    changed = replace(result, initial=reversed_groups)
    assert changed == result
    assert replay.first_difference([result], [changed]) == (
        f"{result.story_id} · initial Circle order changed."
    )
    point = next(s for s in result.steps if s.location.phase == "scenario")
    location = point.location
    changed = replace(
        result,
        steps=tuple(replace(s, commentary="Changed") if s is point else s for s in result.steps),
    )
    difference = replay.first_difference([result], [changed])
    assert difference == (
        f"{result.story_id} · scenario step {location.number} in {location.group_key}"
        " — commentary changed."
    )


def test_replay_compares_order_and_location_before_later_differences() -> None:
    first = run(case_correct_settled_rent)
    other = run(case_two_receipts_named_paint)
    assert replay.first_difference([first], [run(case_correct_settled_rent)]) is None
    assert replay.first_difference([first, other], [other, first]) == (
        f"Story 1 changed from {first.story_id} to {other.story_id}."
    )
    assert replay.first_difference([first], [first, other]) == (
        f"{other.story_id} appeared only on the second replay."
    )
    assert replay.first_difference([first, other], [first]) == (
        f"{other.story_id} was missing on the second replay."
    )
    assert replay.first_difference([first], [replace(first, description="New description")]) == (
        f"{first.story_id} · description changed."
    )
    shortened = replace(first, steps=first.steps[:-1])
    assert replay.first_difference([first], [shortened]) == (
        f"{first.story_id} · scenario step {first.steps[-1].location.number} "
        "appeared only on the first replay."
    )
    setup, *rest = first.steps
    changed = replace(first, steps=(replace(setup, commentary="New note"), *rest))
    assert replay.first_difference([first], [changed]) == (
        f"{first.story_id} · fixture {setup.location.story_id} step 1 — commentary changed."
    )


def test_replay_distinguishes_an_unchanged_snapshot_from_a_copy() -> None:
    result = run(case_correct_settled_rent)
    *earlier, check = result.steps
    assert check.before is check.after
    copied = replace(check, after=replace(check.after))
    second = replace(result, steps=(*earlier, copied))
    assert result == second
    assert replay.first_difference([result], [second]) == (
        f"{result.story_id} · scenario step {check.location.number} "
        "— after references a different snapshot."
    )


def test_unstable_display_names_block_completion(inbox: Path) -> None:
    folder = _rent(research.start("rent"))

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
    assert not research.list_findings() and not (inbox.parent / "last-number").exists()


def test_empty_generator_and_unknown_focus_fail_verification(inbox: Path) -> None:
    _rent(inbox / "001-rent")

    @scenario(id="empty.story", start=september_rent_due)
    def empty() -> Steps:
        """No checks."""
        yield from ()

    with patch.object(replay, "_scenarios_in", return_value=[empty]):
        checked = research.finding(1).verify()
    assert len(checked.issues) == 2
    assert "no assertion" in checked.issues[0].message
    assert "Unknown case" in checked.issues[1].message


def test_new_work_resumes_in_place_and_is_invisible_to_review(inbox: Path) -> None:
    folder = research.start("rent")
    assert folder == inbox / "WIP-rent"
    assert not (inbox.parent / "last-number").exists()
    (folder / "finding.md").write_text("incomplete TOML", encoding="utf8")
    (folder / "cases.py").write_text("invalid python", encoding="utf8")
    empty = research.start("bills")
    assert research.unfinished() == [empty, folder]
    assert research.start("rent") == folder
    assert (folder / "finding.md").read_text() == "incomplete TOML"
    with patch.object(replay, "run_path", side_effect=AssertionError("ran WIP")):
        assert research.list_findings() == []
        assert research.brief() == ""
        assert research.verify_all() == []


def test_new_work_can_replay_and_render_without_a_number(inbox: Path) -> None:
    folder = _rent(research.start("rent"))
    item = research.read_finding(folder)
    assert item.number is None
    checked = item.verify()
    assert not checked.issues
    assert not (inbox.parent / "last-number").exists()
    (selected,) = item.for_review(checked.runs, qualify=True)
    assert selected.story_id == f"WIP-rent/{item.example}"
    fragment = viewer.render_finding(
        item, checked.runs, interpretations={item.example: _PAINT_NOTE}
    )
    assert _payload(fragment)["source"] == "WIP-rent"


def test_completion_order_assigns_numbers_and_never_reuses_retired_ids(inbox: Path) -> None:
    later = _rent(research.start("rent"))
    first = _rent(research.start("bills"))
    checked = research.complete(first)
    assert checked.finding.path == inbox / "001-bills" / "finding.md"
    assert checked.finding == research.finding(1)
    assert not first.exists()
    (inbox / "001-bills").rename(inbox.parent / "001-bills")

    checked = research.complete(later)
    assert research.list_findings() == [checked.finding]
    assert checked.finding.path == inbox / "002-rent" / "finding.md"
    assert (inbox.parent / "last-number").read_text().strip() == "2"
    assert not research.unfinished()


@pytest.mark.parametrize("slug", ["../rent", "Rent", "008-rent", "1000-new", "WIP-rent", ""])
def test_new_work_requires_an_unambiguous_slug(inbox: Path, slug: str) -> None:
    with pytest.raises(ValueError, match="slug"):
        research.start(slug)
    assert not inbox.exists()


def test_only_local_wip_folders_can_be_completed(inbox: Path) -> None:
    for folder in (inbox / "001-rent", inbox.parent / "WIP-rent"):
        with pytest.raises(ValueError, match="research.start"):
            research.complete(_rent(folder))
        assert folder.exists()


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
def test_invalid_work_stays_in_place_for_correction(inbox: Path, source: str, error: str) -> None:
    folder = _rent(research.start("rent"))
    (folder / "cases.py").write_text(source, encoding="utf8")
    with pytest.raises(ValueError, match=error):
        research.complete(folder)
    assert research.unfinished() == [folder] and not (inbox.parent / "last-number").exists()
    assert not research.complete(_rent(folder)).issues


def test_duplicate_ids_within_one_finding_block_completion_before_execution(inbox: Path) -> None:
    folder = _rent(research.start("water"))
    with (folder / "cases.py").open("a", encoding="utf8") as cases:
        cases.write("case_other = case_correct_settled_rent\n")
    with patch.object(replay, "run") as execute:
        with pytest.raises(ValueError, match="duplicate scenario"):
            research.complete(folder)
        execute.assert_not_called()
    assert not research.list_findings()


def test_shared_story_ids_work_across_findings_and_compare_without_collisions(inbox: Path) -> None:
    _rent(inbox / "001-rent")
    with patch.object(replay, "run", wraps=run) as execute:
        checked = research.complete(_rent(research.start("other")))
        assert execute.call_count == 2
    assert not research.verify_all()
    first, other = research.finding(1), checked.finding
    assert first.example == other.example == case_correct_settled_rent.id
    with pytest.raises(ValueError, match="separately"):
        first.for_review(first.replay() + checked.runs)
    (left,) = first.for_review(first.replay(), qualify=True)
    (right,) = other.for_review(checked.runs, qualify=True)
    assert left.story_id == f"001/{first.example}"
    assert right.story_id == f"002/{other.example}"
    assert checked.runs[0].story_id == other.example
    notes = {
        left.story_id: replace(_PAINT_NOTE, compare_to=right.story_id),
        right.story_id: replace(_PAINT_NOTE, compare_to=left.story_id),
    }
    data = _payload(viewer.render([left, right], interpretations=notes))
    for source, note in notes.items():
        assert data["focus"][source]["interpretation"]["compare_to"] == note.compare_to


def test_extension_withdraws_then_restores_the_same_number_and_notes(inbox: Path) -> None:
    live = _rent(inbox / "008-rent")
    (live / "notes.md").write_text("Review", encoding="utf8")
    folder = research.start(8)
    assert folder == inbox / "WIP-008-rent"
    assert not live.exists()
    assert research.read_finding(folder).number == 8
    (folder / "cases.py").write_text("invalid python", encoding="utf8")
    with pytest.raises(ValueError, match="SyntaxError"):
        research.complete(folder)
    assert research.unfinished() == [folder]
    assert not research.brief() and not research.verify_all()
    with pytest.raises(ValueError, match="in progress"):
        research.finding(8)
    assert research.start(8) == folder
    assert (folder / "cases.py").read_text() == "invalid python"

    # The missing number is still taken, even without a counter.
    assert research.complete(_rent(research.start("bills"))).finding.number == 9
    checked = research.complete(_rent(folder, kind="surprise"))
    assert checked.finding == research.finding(8)
    assert checked.finding.kind == "surprise"
    assert checked.finding.path.parent == live
    assert (live / "notes.md").read_text() == "Review"
    assert (inbox.parent / "last-number").read_text().strip() == "9"
    assert not research.unfinished()


def test_start_by_slug_cannot_duplicate_or_withdraw_a_numbered_finding(inbox: Path) -> None:
    live = _rent(inbox / "008-rent")
    with pytest.raises(ValueError, match=r"start\(8\)"):
        research.start("rent")
    assert live.exists() and not research.unfinished()
    folder = research.start(8)
    with pytest.raises(ValueError, match=r"start\(8\)"):
        research.start("rent")
    assert research.unfinished() == [folder]


def test_conflicting_extension_cannot_overwrite_a_numbered_finding(inbox: Path) -> None:
    live = _rent(inbox / "008-rent")
    conflict = _rent(inbox / "WIP-008-other")
    with pytest.raises(ValueError, match="duplicate inbox number"):
        research.start(8)
    with pytest.raises(ValueError, match="duplicate inbox number"):
        research.complete(conflict)
    assert live.is_dir() and conflict.is_dir()


def test_interrupted_rename_leaves_new_work_resumable(inbox: Path) -> None:
    folder = _rent(research.start("rent"))
    with (
        patch.object(Path, "rename", side_effect=KeyboardInterrupt),
        pytest.raises(KeyboardInterrupt),
    ):
        research.complete(folder)
    assert not (inbox.parent / "last-number").exists()
    assert not research.list_findings()
    assert research.start("rent") == folder
    assert research.complete(folder).finding.number == 1


def test_invalid_last_number_blocks_only_new_number_assignment(inbox: Path) -> None:
    (inbox.parent / "last-number").write_text("unknown", encoding="ascii")
    _rent(inbox / "008-rent")
    assert research.list_findings() == [research.finding(8)]
    assert "008 · Coverage" in research.brief()
    assert research.complete(research.start(8)).finding.number == 8
    folder = _rent(research.start("new-finding"))
    with pytest.raises(ValueError, match="last issued"):
        research.complete(folder)
    assert research.unfinished() == [folder]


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
    point = checked.runs[0].focus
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
