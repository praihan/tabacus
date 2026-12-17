"""Contracts between the local tools and Casebook's structured results."""

import json
from dataclasses import asdict, replace
from html import unescape
from pathlib import Path
from typing import Any
from unittest.mock import patch

import pytest

from casebook import (
    GroupedSteps,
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
from casebook.results import CheckResult, Rejected
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import september_rent_due
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint
from scenarios.settlement.test_plans import case_half_payment_changes_both_recipients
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
    item = _rent(inbox / "rent")
    cases = item / "cases.py"
    cases.write_text('raise AssertionError("Executed evidence")', encoding="utf-8")
    assert (
        research.brief() == "rent · Coverage\nRent\nJo’s payment still counts after the correction."
    )
    assert research.finding("rent").cases == cases

    item.rename(inbox.parent / item.name)
    assert not research.brief()
    assert not research.verify_all()
    with pytest.raises(ValueError, match="Unknown finding 'rent'"):
        research.finding("rent")


def test_moved_finding_can_replay_verify_and_render_without_an_inbox(inbox: Path) -> None:
    moved = _rent(inbox.parent / "elsewhere" / "rent")
    with patch.object(Path, "glob", side_effect=AssertionError("read other findings")):
        item = research.read_finding(moved)
        checked = item.verify()
        assert checked.finding is item
        assert checked.runs == (run(case_correct_settled_rent),)
        assert checked.issues == checked.blockers == checked.failures == ()
        assert checked.for_review() == research.ReviewCases(checked.runs[0])
        fragment = viewer.render_finding(checked, example=_PAINT_NOTE)
        assert _payload(fragment)["source"] == "finding/rent"


def test_finding_name_and_cases_follow_the_record_path(inbox: Path) -> None:
    original = research.read_finding(_rent(inbox / "rent"))
    moved = replace(original, path=inbox / "WIP-rent-correction" / "finding.md")
    assert moved.name == "rent-correction"
    assert moved.cases == moved.path.parent / "cases.py"
    assert moved.title == original.title and original.name == "rent"


def test_review_keeps_the_original_evidence_after_edits(inbox: Path) -> None:
    folder = _rent(inbox / "rent")
    checked = research.finding("rent").verify()
    (original,) = checked.runs
    checked.finding.cases.write_text("invalid python", encoding="utf8")
    (folder / "finding.md").write_text(_record().replace("# Rent", "# New"), encoding="utf8")

    selection = checked.for_review()
    assert isinstance(selection, research.ReviewCases) and selection.example is original
    assert selection.control is None and selection.runs == (original,)
    fragment = viewer.render_finding(checked, example=_PAINT_NOTE)
    assert _payload(fragment)["title"] == "Rent"

    broken = research.finding("rent").verify()
    assert broken.finding.title == "New"
    assert broken.runs == () and not broken.failures
    assert broken.blockers == broken.issues
    with pytest.raises(ValueError, match="SyntaxError"):
        broken.for_review()
    with pytest.raises(ValueError, match="SyntaxError"):
        viewer.render_finding(broken)


def test_one_finding_is_independent_of_bad_metadata_and_declarations(inbox: Path) -> None:
    invalid = _rent(inbox / "broken", kind="invalid")
    (invalid / "cases.py").write_text("invalid python", encoding="utf8")
    _rent(inbox / "rent")
    with pytest.raises(ValueError, match="finding.md: kind"):
        research.list_findings()

    with patch.object(replay, "run", wraps=run) as execute:
        (issue,) = research.verify_all()
        assert issue.name == "broken" and "kind" in issue.message
        assert execute.call_count == 2

    item = research.finding("rent")
    with patch.object(replay, "run_path", wraps=replay.run_path) as load:
        assert not item.verify().issues
        assert [call.args[0] for call in load.call_args_list] == [str(item.cases)] * 2
    extension = _rent(research.reopen("rent"), kind="surprise")
    assert research.complete(extension).finding.kind == "surprise"
    assert research.complete(_rent(research.start("bills"))).finding.name == "bills"


def test_verify_all_reloads_each_file_twice_and_isolates_broken_stories(inbox: Path) -> None:
    first = _rent(inbox / "rent")
    other = _rent(inbox / "water")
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
    fragment = viewer.render(result, title=title)
    assert title not in fragment
    payload = _payload(fragment)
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


_PAINT_NOTE = viewer.Interpretation(
    question="Why does Jo owe less at Home?",
    explanation="The paint charge fell from $20 to $12.",
    takeaway="The Studio receipt has the same name and stays at $50.",
)


def test_temporary_focus_uses_the_actual_attempt_in_its_circle() -> None:
    result = run(case_two_receipts_named_paint)
    # The Studio action between the Home edits is in another Circle.
    correction = result.attempts[2]
    focus = viewer.Focus(step=correction, member=jo)
    note = viewer.Guide(interpretation=_PAINT_NOTE, focus=focus)
    case = viewer.Case(result, label="Home", guide=note)
    (story,) = _payload(viewer.render(case))["stories"]
    guide = story["focus"]
    assert guide["group_key"] == "home" and guide["event"] == 2
    assert guide["member_id"] == jo.id
    assert guide["interpretation"]["question"] == _PAINT_NOTE.question
    assert guide["compare_to"] is None
    plain = viewer.Case(result, guide=viewer.Guide(focus=focus))
    (plain_story,) = _payload(viewer.render(plain))["stories"]
    assert plain_story["focus"] == {**guide, "interpretation": None}
    assert result.focus is None and story["steps"][2]["focus_member_id"] is None

    with pytest.raises(ValueError, match="does not belong"):
        viewer.Focus(step=correction, member=member("Guest", id=99))
    assert result.attempts == result.steps[:3]


def test_temporary_focus_rejects_an_equal_step_from_another_execution() -> None:
    first = run(case_two_receipts_named_paint)
    second = run(case_two_receipts_named_paint)
    assert first == second
    focus = viewer.Focus(step=first.attempts[2], member=jo)
    with pytest.raises(ValueError, match="this execution"):
        viewer.Case(second, guide=viewer.Guide(interpretation=_PAINT_NOTE, focus=focus))


def test_casebook_focus_cannot_be_replaced_by_the_walkthrough() -> None:
    result = run(case_correct_settled_rent)
    focus = viewer.Focus(step=result.attempts[0], member=maya)
    with pytest.raises(ValueError, match="already has a Casebook focus"):
        viewer.Case(result, guide=viewer.Guide(interpretation=_PAINT_NOTE, focus=focus))


def test_plain_replay_opens_at_the_casebook_focus_without_an_interpretation() -> None:
    result = run(case_correct_settled_rent)
    (story,) = _payload(viewer.render(result))["stories"]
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
    guide = viewer.Guide(interpretation=_PAINT_NOTE, compare_to=other)
    case = viewer.Case(result, guide=guide)
    with pytest.raises(ValueError, match="cannot link to itself"):
        replace(case, guide=replace(guide, compare_to=result))
    with pytest.raises(ValueError, match="run in this walkthrough"):
        other_case = viewer.Case(replace(other), guide=viewer.Guide(interpretation=_PAINT_NOTE))
        viewer.render(case, other_case)
    with pytest.raises(ValueError, match="only once"):
        viewer.render(case, case)


def test_case_settings_follow_the_run_in_menu_order() -> None:
    marked = run(case_correct_settled_rent)
    plain = run(case_two_receipts_named_paint)
    guide = viewer.Guide(interpretation=_PAINT_NOTE, compare_to=plain)
    case = viewer.Case(marked, label="Rent", guide=guide)
    left, right = _payload(viewer.render(case, plain))["stories"]
    assert left["label"] == "Rent" and right["label"] == plain.title
    assert left["focus"]["compare_to"] == right["case_id"]
    assert right["focus"] is None
    assert _payload(viewer.render(plain, case))["stories"] == [right, left]
    with pytest.raises(ValueError, match="nonempty label"):
        replace(case, label=" ")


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
        ('status = "open"', "unknown fields"),
        ('control = { story_id = "other", event = 1, member_id = 1 }', "story ID"),
        ('control = "   "', "story ID"),
        (f'control = "{case_correct_settled_rent.id}"', "different case"),
    ],
)
def test_inbox_rejects_malformed_records(inbox: Path, invalid: str, error: str) -> None:
    _rent(inbox / "rent", invalid)
    with pytest.raises(ValueError, match=f"finding.md: .*{error}"):
        research.list_findings()


def test_invalid_category_lists_the_allowed_finding_kinds(inbox: Path) -> None:
    _rent(inbox / "rent", kind="other")
    with pytest.raises(
        ValueError, match="kind must be one of surprise, ambiguity, contradiction, coverage"
    ):
        research.finding("rent")


def test_invalid_folder_is_reported_without_blocking_other_findings(inbox: Path) -> None:
    _rent(inbox / "rent")
    _rent(inbox / "bad_name")
    with pytest.raises(ValueError, match="Invalid finding name 'bad_name'"):
        research.list_findings()
    (issue,) = research.verify_all()
    assert issue.name == "bad_name" and issue.kind == "authoring"
    assert research.finding("rent").name == "rent"


def test_shared_brief_includes_every_kind_in_name_order(inbox: Path) -> None:
    _rent(inbox / "water", kind="contradiction")
    _rent(inbox / "bills", kind="ambiguity")
    _rent(inbox / "tickets", kind="surprise")
    _rent(inbox / "rent", kind="coverage")
    assert [f.name for f in research.list_findings()] == ["bills", "rent", "tickets", "water"]
    entries = research.brief().split("\n\n")
    assert [entry.splitlines()[0] for entry in entries] == [
        "bills · Ambiguity",
        "rent · Coverage",
        "tickets · Surprise",
        "water · Contradiction",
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
    folder = _rent(inbox / "rent")
    (folder / "finding.md").write_text(_record() + "\n" + body, encoding="utf8")
    item = research.finding("rent")
    assert item.summary == "Jo’s payment still counts after the correction."
    assert research.brief().splitlines() == ["rent · Coverage", "Rent", item.summary]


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
    folder = _rent(inbox / "rent")
    header = _record().partition("# Rent")[0]
    (folder / "finding.md").write_text(header + body, encoding="utf8")
    with pytest.raises(ValueError, match=error):
        research.read_finding(folder)


@pytest.mark.parametrize("missing", ["kind", "example"])
def test_required_fields_cannot_be_omitted(inbox: Path, missing: str) -> None:
    folder = _rent(inbox / "rent")
    lines = [line for line in _record().splitlines() if not line.startswith(f"{missing} =")]
    (folder / "finding.md").write_text("\n".join(lines), encoding="utf8")
    with pytest.raises(ValueError, match=missing):
        research.finding("rent")


def _verify_story(inbox: Path, story: Scenario) -> research.Verification:
    folder = _rent(inbox / "example")
    (folder / "finding.md").write_text(_record(story_id=story.id), encoding="utf8")
    with patch.object(replay, "_scenarios_in", return_value=[story]):
        return research.finding("example").verify()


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

    checked = _verify_story(inbox, paint)
    assert not checked.issues
    with patch.object(replay, "run", side_effect=AssertionError):
        (result,) = checked.for_review().runs
        circles = result.at_focus()
        fragment = viewer.render_finding(checked, example=_PAINT_NOTE)
    assert circles["studio"].balances[jo].cents == 5000
    assert result.final["studio"].balances[jo].cents == 0
    assert circles["home"] is result.final["home"]
    (story,) = _payload(fragment)["stories"]
    guidance = story["focus"]
    assert guidance["group_key"] == "home" and guidance["event"] == 2
    assert guidance["interpretation"]["question"] == _PAINT_NOTE.question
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
    fragment = viewer.render_finding(verified, example=_PAINT_NOTE)
    assert note not in fragment
    data = _payload(fragment)
    guide = data["stories"][0]["focus"]
    assert guide["event"] == (4 if insert_trial else 3)
    assert guide["member_id"] == point.focus_member.id == jo.id
    assert point.after.balances[jo].cents == -1200
    assert point.commentary == claim
    steps = data["stories"][0]["steps"]
    assert [s["commentary"] for s in steps if s["commentary"]] == [note, claim, "Later receipt."]
    assert [s["commentary"] for s in steps if s["focus_member_id"] == jo.id] == [claim]
    assert guide["interpretation"]["question"] == _PAINT_NOTE.question


def test_review_links_the_example_and_control_with_or_without_notes(inbox: Path) -> None:
    first, second = case_correct_settled_rent, case_correction_stops_at_next_definition
    _rent(inbox / "rent", f'control = "{second.id}"')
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
        fragment = viewer.render_finding(checked, example=a, control=b)
        left, right = _payload(fragment)["stories"]
        assert (left["label"], right["label"]) == ("Example", "Control")
        assert (left["story_id"], right["story_id"]) == (first.id, second.id)
        for story, target, note in ((left, right, a), (right, left, b)):
            assert story["focus"]["interpretation"] == (asdict(note) if note else None)
            assert story["focus"]["compare_to"] == target["case_id"]


def test_chapters_use_the_verified_replay_without_changing_either_focus(inbox: Path) -> None:
    first, second = case_correct_settled_rent, case_correction_stops_at_next_definition
    _rent(inbox / "rent", f'control = "{second.id}"')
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
    data = _payload(page)
    narrative = data.pop("narrative")
    assert narrative["headline"] == story.headline
    assert data == _payload(plain)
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
    data = _payload(viewer.render(result, narrative=viewer.Narrative(chapters=(chapter,))))
    (page,) = data.pop("narrative")["pages"]
    assert data == _payload(viewer.render(result))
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
    data = _payload(page)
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
        data = _payload(viewer.render(*cases, narrative=story))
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
    case = viewer.Case(result, guide=viewer.Guide(interpretation=_PAINT_NOTE))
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
    case = viewer.Case(result, guide=viewer.Guide(interpretation=_PAINT_NOTE))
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
    data = _payload(viewer.render(case, narrative=viewer.Narrative(chapters=(chapter,))))
    (page,) = data["narrative"]["pages"]
    assert page["at"]["position"] == 4
    assert page["reference"]["position"] == 2
    assert page["at"]["member"]["name"] == maya.name
    assert data["stories"][0]["focus"]["member_id"] == jo.id


def test_single_example_has_no_control_or_link(inbox: Path) -> None:
    checked = _verify_story(inbox, case_correct_settled_rent)
    fragment = viewer.render_finding(checked)
    (story,) = _payload(fragment)["stories"]
    assert story["label"] == "Example" and story["focus"]["compare_to"] is None
    assert story["focus"]["interpretation"] is None
    with pytest.raises(ValueError, match="has no control"):
        viewer.render_finding(checked, example=_PAINT_NOTE, control=_PAINT_NOTE)


def test_unmarked_ending_has_no_interpretation() -> None:
    result = run(case_two_receipts_named_paint)
    assert _payload(viewer.render(result))["stories"][0]["focus"] is None
    with pytest.raises(ValueError, match="needs a focus"):
        viewer.Case(result, guide=viewer.Guide(interpretation=_PAINT_NOTE))
    with pytest.raises(ValueError, match="needs a focus"):
        guide = viewer.Guide(compare_to=run(case_correct_settled_rent))
        viewer.Case(result, guide=guide)


def test_lost_research_focus_is_reported_instead_of_showing_the_ending(inbox: Path) -> None:
    checked = _verify_story(inbox, case_two_receipts_named_paint)
    (blocker,) = checked.blockers
    assert blocker.kind == "authoring" and "needs a focus" in blocker.message
    assert not checked.failures
    with pytest.raises(ValueError, match="did not reach a focus"):
        checked.runs[0].at_focus()
    with pytest.raises(ValueError, match="needs a focus"):
        checked.for_review()
    with pytest.raises(ValueError, match="needs a focus"):
        viewer.render_finding(checked)


def test_completion_keeps_a_reproducible_failed_expectation_for_review(inbox: Path) -> None:
    folder = _rent(research.start("rent"))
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
    payload = _payload(viewer.render_finding(checked))
    assert payload == _payload(viewer.render_finding(checked, example=_PAINT_NOTE))
    draft = viewer.Chapter(run=passing, title="Payment", narration="A passing variation.")
    story = viewer.Narrative(chapters=(draft,))
    assert payload == _payload(viewer.render_finding(checked, narrative=story))
    assert "narrative" not in _payload(viewer.render(passing, failed, narrative=story))
    (story,) = payload["stories"]
    assert payload["source"] == "finding/rent"
    assert not story["passed"] and story["story_id"] == failed.story_id
    assert story["focus"] is None


def test_a_failure_only_on_the_second_replay_is_explained(inbox: Path) -> None:
    item = research.read_finding(_rent(inbox / "rent"))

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
        viewer.render_finding(checked, example=_PAINT_NOTE)


@scenario(id="rent.unpaid", start=september_rent_due)
def _unpaid_rent() -> Steps:
    """Jo still owes rent."""
    yield expect(jo.is_settled())


def test_review_keeps_all_failed_stories_in_declaration_order(inbox: Path) -> None:
    item = research.read_finding(_rent(inbox / "rent"))
    stories = [_unpaid_rent, case_correct_settled_rent, replace(_unpaid_rent, id="rent.again")]
    with patch.object(replay, "_scenarios_in", return_value=stories):
        checked = item.verify()
    selected = checked.for_review()
    assert isinstance(selected, research.FailedCases)
    first, last = selected.runs
    assert first is checked.runs[0] and last is checked.runs[2]
    data = _payload(viewer.render_finding(checked))
    assert [story["story_id"] for story in data["stories"]] == [first.story_id, last.story_id]


def test_unchanged_failure_is_reported_once_when_another_story_changes(inbox: Path) -> None:
    item = research.read_finding(_rent(inbox / "rent"))

    failed = run(_unpaid_rent)
    passing = run(case_correct_settled_rent)
    changed = replace(passing, title="A different title")
    with patch.object(replay, "run_file", side_effect=[[failed, passing], [failed, changed]]):
        checked = item.verify()
    assert [issue.kind for issue in checked.issues] == ["failure", "unstable"]
    assert checked.runs == (failed, passing)


def test_story_error_keeps_the_casebook_location_and_any_first_run(inbox: Path) -> None:
    item = research.read_finding(_rent(inbox / "rent"))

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
    _rent(inbox / "rent")
    folder = _rent(research.start("bills"))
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
        _verify_story(inbox, _unpaid_rent)


def test_failed_variation_does_not_hide_an_invalid_example(inbox: Path) -> None:
    _rent(inbox / "rent")

    with patch.object(replay, "_scenarios_in", return_value=[_unpaid_rent]):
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
    point = next(s for s in result.attempts if s.location.phase == "scenario")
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


def test_replay_names_the_changed_value_in_a_check() -> None:
    first = run(_unpaid_rent)
    *setup, check = first.steps
    assert isinstance(check, CheckResult)
    revised = replace(check, checked=(jo.is_settled(), dollars(0), dollars(-300)))
    second = replace(first, steps=(*setup, revised))
    assert replay.first_difference([first], [second]) == (
        f"{first.story_id} · scenario step 1 — observation.actual.cents changed."
    )


def test_replay_locates_a_check_replaced_by_an_attempt_after_setup() -> None:
    def pay_rent() -> Steps:
        yield jo.pays(maya, dollars(400), on=day("2026-09-29"), id="rent").recorded_by(
            jo, at=instant("2026-10-01 17:00Z")
        )

    first = run(_unpaid_rent)
    second = run(replace(_unpaid_rent, steps=pay_rent))
    assert replay.first_difference([first], [second]) == (
        f"{first.story_id} · scenario step 1 — step changed."
    )


def test_replay_distinguishes_an_unchanged_snapshot_from_a_copy() -> None:
    result = run(case_correct_settled_rent)
    *earlier, check = result.steps
    assert check.before is check.after
    copied = replace(check, before=replace(check.before))
    second = replace(result, steps=(*earlier, copied))
    assert result == second
    assert replay.first_difference([result], [second]) == (
        f"{result.story_id} · scenario step {check.location.number} "
        "— before references a different snapshot."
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
    assert not research.list_findings()


def test_empty_generator_and_unknown_focus_fail_verification(inbox: Path) -> None:
    _rent(inbox / "rent")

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

    checked = _verify_story(inbox, payment)
    assert checked.runs[0].passed and checked.runs[0].focus is not None
    (issue,) = checked.blockers
    assert issue.kind == "authoring" and "no assertion or rejection" in issue.message


def test_new_work_resumes_in_place_and_is_invisible_to_review(inbox: Path) -> None:
    folder = research.start("rent")
    assert folder == inbox / "WIP-rent"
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


def test_name_and_viewer_source_survive_completion(inbox: Path) -> None:
    folder = _rent(research.start("rent-correction"))
    item = research.read_finding(folder)
    assert item.name == "rent-correction" and item.title == "Rent"
    checked = item.verify()
    assert not checked.issues
    (selected,) = checked.for_review().runs
    assert selected is checked.runs[0] and selected.story_id == item.example
    fragment = viewer.render_finding(checked, example=_PAINT_NOTE)
    assert _payload(fragment)["source"] == "finding/rent-correction"

    completed = research.complete(folder)
    assert completed.finding == research.finding(item.name)
    assert completed.finding.path == inbox / item.name / "finding.md"
    assert not folder.exists() and not research.unfinished()
    assert _payload(viewer.render_finding(completed, example=_PAINT_NOTE)) == _payload(fragment)


def test_retiring_a_finding_frees_its_name(inbox: Path) -> None:
    live = _rent(inbox / "rent")
    live.rename(inbox.parent / "rent")
    with patch.object(Path, "glob", side_effect=AssertionError("scanned other findings")):
        checked = research.complete(_rent(research.start("rent"), kind="surprise"))
        assert checked.finding == research.finding("rent")
    assert checked.finding.kind == "surprise"
    assert research.read_finding(inbox.parent / "rent").kind == "coverage"


@pytest.mark.parametrize(
    "name", ["../rent", "Rent", "3-rent", "WIP-rent", "a--b", "rent-", "a_b", "", "8"]
)
def test_operations_require_valid_finding_names(inbox: Path, name: str) -> None:
    for operation in (research.start, research.reopen, research.finding):
        with pytest.raises(ValueError, match="Invalid finding name"):
            operation(name)
    assert not inbox.exists()


def test_names_cannot_collide_with_the_wip_prefix(inbox: Path) -> None:
    folder = _rent(research.start("rent"))
    for operation in (research.start, research.finding, research.reopen):
        with pytest.raises(ValueError, match="wip- prefix is reserved"):
            operation("wip-rent")
    assert research.unfinished() == [folder]
    assert not research.list_findings()


def test_only_local_wip_folders_can_be_completed(inbox: Path) -> None:
    for folder in (inbox / "rent", inbox.parent / "WIP-rent"):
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
    assert research.unfinished() == [folder]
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
    _rent(inbox / "rent")
    with patch.object(replay, "run", wraps=run) as execute:
        checked = research.complete(_rent(research.start("other")))
        assert execute.call_count == 2
    assert not research.verify_all()
    first = research.finding("rent").verify()
    shared_id = first.finding.example
    assert shared_id == checked.finding.example
    (left,) = first.for_review().runs
    (right,) = checked.for_review().runs
    assert left is first.runs[0] and right is checked.runs[0]
    assert left == right and left is not right
    left_guide = viewer.Guide(interpretation=_PAINT_NOTE, compare_to=right)
    right_guide = viewer.Guide(interpretation=_PAINT_NOTE, compare_to=left)
    left_case = viewer.Case(left, label="First", guide=left_guide)
    right_case = viewer.Case(right, label="Second", guide=right_guide)
    fragment = viewer.render(left_case, right_case)
    a, b = _payload(fragment)["stories"]
    assert a["story_id"] == b["story_id"] == left.story_id == right.story_id == shared_id
    assert a["case_id"] != b["case_id"]
    assert a["focus"]["compare_to"] == b["case_id"]
    assert b["focus"]["compare_to"] == a["case_id"]
    assert a["steps"][-1]["location"]["story_id"] == shared_id
    assert _payload(viewer.render(right_case, left_case))["stories"] == [b, a]

    # Even identical labels and story IDs must leave a reachable comparison target.
    same_label = replace(right_case, label=left_case.label)
    one, two = _payload(viewer.render(left_case, same_label))["stories"]
    assert one["case_id"] != two["case_id"]
    assert one["focus"]["compare_to"] == two["case_id"]

    # A fresh pair of equal results produces the same presentation identifiers.
    again_left, again_right = run(case_correct_settled_rent), run(case_correct_settled_rent)
    assert (
        viewer.render(
            replace(left_case, run=again_left, guide=replace(left_guide, compare_to=again_right)),
            replace(right_case, run=again_right, guide=replace(right_guide, compare_to=again_left)),
        )
        == fragment
    )


def test_reopening_withdraws_then_restores_the_same_name_and_notes(inbox: Path) -> None:
    live = _rent(inbox / "rent")
    (live / "notes.md").write_text("Review", encoding="utf8")
    folder = research.reopen("rent")
    assert folder == inbox / "WIP-rent"
    assert not live.exists()
    assert research.read_finding(folder).name == "rent"
    (folder / "cases.py").write_text("invalid python", encoding="utf8")
    with pytest.raises(ValueError, match="SyntaxError"):
        research.complete(folder)
    assert research.unfinished() == [folder]
    assert not research.brief() and not research.verify_all()
    for operation in (research.finding, research.reopen):
        with pytest.raises(ValueError, match="in progress"):
            operation("rent")
    assert research.start("rent") == folder
    assert (folder / "cases.py").read_text() == "invalid python"

    checked = research.complete(_rent(folder, kind="surprise"))
    assert checked.finding == research.finding("rent")
    assert checked.finding.kind == "surprise"
    assert checked.finding.path.parent == live
    assert (live / "notes.md").read_text() == "Review"
    assert not research.unfinished()


def test_only_explicit_reopen_withdraws_a_completed_finding(inbox: Path) -> None:
    with pytest.raises(ValueError, match="Unknown finding 'rent'"):
        research.reopen("rent")
    live = _rent(inbox / "rent")
    with pytest.raises(ValueError, match=r"research\.reopen\('rent'\)"):
        research.start("rent")
    assert live.exists() and not research.unfinished()


def test_conflicting_folders_cannot_overwrite_each_other(inbox: Path) -> None:
    live = _rent(inbox / "rent")
    conflict = _rent(inbox / "WIP-rent")
    for operation in (research.finding, research.start, research.reopen):
        with pytest.raises(ValueError, match="Conflicting finding folders"):
            operation("rent")
    with pytest.raises(ValueError, match="Conflicting finding folders"):
        research.complete(conflict)
    with pytest.raises(ValueError, match="Conflicting finding folders"):
        research.list_findings()
    (issue,) = research.verify_all()
    assert issue.name == "rent" and issue.kind == "authoring"
    assert live.is_dir() and conflict.is_dir()


def test_interrupted_rename_leaves_new_work_resumable(inbox: Path) -> None:
    folder = _rent(research.start("rent"))
    with (
        patch.object(Path, "rename", side_effect=KeyboardInterrupt),
        pytest.raises(KeyboardInterrupt),
    ):
        research.complete(folder)
    assert not research.list_findings()
    assert research.start("rent") == folder
    assert research.complete(folder).finding.name == "rent"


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
