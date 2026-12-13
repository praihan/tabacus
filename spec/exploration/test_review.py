"""Exercise the operator commands against a temporary inbox."""

import json
from dataclasses import replace
from html import unescape
from pathlib import Path
from runpy import run_path
from shutil import copytree
from unittest.mock import patch

import pytest
from click.testing import CliRunner

from exploration import __main__ as commands
from exploration import candidates, replay, session, viewer, visuals
from exploration.__main__ import cli


@pytest.fixture
def runner() -> CliRunner:
    """Exercise the review handoff and verification commands in process."""
    return CliRunner()


def _card(folder: Path, status: str = "open", extra: str = "") -> None:
    (folder / "finding.md").write_text(
        f'+++\nstatus = "{status}"\n{extra}\n+++\n\n# An example\n',
        encoding="utf-8",
    )


@pytest.fixture
def entry(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Use a private inbox with a passing example and one action for the timeline."""
    monkeypatch.setattr(candidates, "ROOT", tmp_path / "spec" / "exploration")
    folder = candidates.ROOT / "findings" / "001-example"
    folder.mkdir(parents=True)
    _card(folder)
    (folder / "cases.py").write_text(
        '''from casebook import circle, day, dollars, expect, instant, member, scenario

a, b = member("A", id=1), member("B", id=2)

@scenario(id="sample", start=circle("Home", members=(a, b)))
def case_home():
    """A covers lunch for B."""
    yield a.pays_for("lunch", dollars(10), on=day("2026-01-01"), split={b: 1}).recorded_by(
        a, at=instant("2026-01-01 12:00Z")
    )
    yield expect(b).owes(dollars(10))
''',
        encoding="utf-8",
    )
    return folder


def test_default_and_explicit_inbox_match(runner: CliRunner, entry: Path) -> None:
    """Both entry points show the numbered title without running a case."""
    with patch.object(replay, "run_path") as load:
        default = runner.invoke(cli, [])
        explicit = runner.invoke(cli, ["inbox"])
    load.assert_not_called()
    assert default.exit_code == explicit.exit_code == 0
    assert default.output == explicit.output
    assert "001  An example" in default.output


@pytest.mark.parametrize("args", [["review"], ["review", "001"]])
def test_conversation_uses_spec_without_writing_decisions(
    runner: CliRunner, entry: Path, args: list[str]
) -> None:
    """Review starts in the research directory and leaves filing to the conversation."""
    original = (entry / "finding.md").read_bytes()
    with patch.object(commands, "launch") as launch, patch.object(replay, "run_path") as load:
        assert runner.invoke(cli, args).exit_code == 0
    load.assert_not_called()
    launch.assert_called_once()
    directory, prompt = launch.call_args.args
    assert directory == candidates.ROOT
    assert "$tabacus-review" in prompt
    assert "REVIEWER.md" in prompt
    assert ("item 001" in prompt) == (len(args) == 2)
    assert (entry / "finding.md").read_bytes() == original


@pytest.mark.parametrize("number", ["404", "oops", "0"])
def test_invalid_numbers_never_start_a_session(runner: CliRunner, entry: Path, number: str) -> None:
    """An invalid focus cannot accidentally launch a general review."""
    with patch.object(commands, "launch") as launch:
        assert runner.invoke(cli, ["review", number]).exit_code == 2
        launch.assert_not_called()


def test_focused_review_and_replay_reach_archived_coverage(runner: CliRunner, entry: Path) -> None:
    """Resolved stories remain accessible by number and leave the open queue."""
    folder = candidates.ROOT / "coverage" / "001-order"
    folder.parent.mkdir()
    entry.rename(folder)
    _card(folder, "resolved")
    assert "Routine coverage (0)" in runner.invoke(cli, ["inbox"]).output
    with patch.object(replay, "run_path") as load:
        assert runner.invoke(cli, ["replay"]).exit_code == 0
        assert "item 001" in runner.invoke(cli, ["review", "1"]).output
        load.assert_not_called()
    assert "B -> A $10.00" in runner.invoke(cli, ["replay", "1"]).output


@pytest.mark.parametrize("status", ["resolved", "dismissed"])
def test_only_open_questions_are_listed_and_replayed(
    runner: CliRunner, entry: Path, status: str
) -> None:
    """Editing discussion status is enough to update the inbox and default replay."""
    _card(entry, status)
    assert "An example" not in runner.invoke(cli, ["inbox"]).output
    assert "PASS" not in runner.invoke(cli, ["replay"]).output
    _card(entry, "open")
    assert "001  An example" in runner.invoke(cli, ["inbox"]).output
    assert "PASS" in runner.invoke(cli, ["replay"]).output


def test_shared_decision_and_later_spec_integration(runner: CliRunner, entry: Path) -> None:
    """A decision can span both queues and later link to a spec document."""
    copytree(entry, candidates.ROOT / "coverage" / "002-other")
    directory = candidates.ROOT / "decisions"
    directory.mkdir()
    record = directory / "D001-order.md"
    body = '+++\nstatus = "accepted"\nfindings = [1, 2]\n+++\n# Stable order'
    record.write_text(body, encoding="utf-8")
    with patch.object(replay, "run_path") as load:
        result = runner.invoke(cli, ["decisions"])
        assert "D001  Stable order" in result.output and "(001, 002)" in result.output
        assert "awaiting spec update" in result.output
        assert runner.invoke(cli, ["validate"]).exit_code == 0
        load.assert_not_called()
    record.write_text(
        body.replace("findings =", 'folded_into = ["rules.md"]\nfindings ='), encoding="utf-8"
    )
    with pytest.raises(ValueError, match="missing spec document"):
        candidates.decisions(candidates.catalog())
    (candidates.ROOT.parent / "rules.md").write_text("Agreement", encoding="utf-8")
    assert "rules.md" in runner.invoke(cli, ["decisions"]).output
    record.write_text(body.replace("[1, 2]", "[404]"), encoding="utf-8")
    with pytest.raises(ValueError, match="inbox numbers"):
        candidates.decisions(candidates.catalog())
    record.write_text(body, encoding="utf-8")
    (directory / "D001-duplicate.md").write_text(body, encoding="utf-8")
    with pytest.raises(ValueError, match="unique decision"):
        candidates.decisions(candidates.catalog())


@pytest.mark.parametrize(
    ("status", "extra"),
    [("maybe", ""), ("open", 'areas = "payments"'), ("resolved", 'areas = ["a", "a"]')],
)
def test_invalid_metadata_names_the_finding(entry: Path, status: str, extra: str) -> None:
    """A broken front matter field names the document to repair."""
    _card(entry, status, extra)
    with pytest.raises(ValueError, match="finding.md"):
        candidates.catalog()


def test_numbers_and_case_ids_are_unique_across_queues(entry: Path) -> None:
    """Two items cannot share a review number or a Casebook ID in a batch."""
    duplicate = copytree(entry, entry.parents[1] / "coverage" / "001-copy")
    with pytest.raises(ValueError, match="Duplicate inbox number"):
        candidates.catalog()
    duplicate.rename(duplicate.with_name("002-copy"))
    seen: set[str] = set()
    first, second = candidates.catalog()
    replay.run_cases(first, seen)
    with pytest.raises(ValueError, match="Duplicate candidate ID"):
        replay.run_cases(second, seen)


def test_failed_replay_reports_the_mismatch(runner: CliRunner, entry: Path) -> None:
    """A failed check prints both the expected and observed amounts."""
    path = entry / "cases.py"
    path.write_text(
        path.read_text(encoding="utf-8").replace("owes(dollars(10))", "owes(dollars(9))"),
        encoding="utf-8",
    )
    result = runner.invoke(cli, ["replay"])
    assert result.exit_code == 1
    assert "$9.00" in result.output and "$10.00" in result.output


def test_visual_evidence_uses_recorded_states(runner: CliRunner, entry: Path) -> None:
    """Amounts are integer cents, with names resolved inside the selected group."""
    result = runner.invoke(visuals.export, ["001"])
    assert result.exit_code == 0
    (story,) = json.loads(result.stdout)
    assert story["story_id"] == "sample" and story["passed"]
    action, check = story["steps"]
    assert action["before"] == story["initial"][0]["state"]
    assert action["after"] == check["before"] == check["after"] == story["final"][0]["state"]
    assert action["observation"]["kind"] == "Accepted"
    assert action["observation"]["edit"]["at"] == "2026-01-01T12:00:00+00:00"
    state = story["states"][action["after"]]
    assert state["members"] == {"1": "A", "2": "B"}
    assert state["balances"] == {"1": 1000, "2": -1000}
    assert state["expenses"]["lunch"]["shares"] == {"2": 1000}
    (transfer,) = state["suggestions"]
    assert (transfer["sender"]["name"], transfer["recipient"]["name"], transfer["amount"]) == (
        "B",
        "A",
        1000,
    )


def test_visual_evidence_reports_failed_checks(runner: CliRunner, entry: Path) -> None:
    """An unsuccessful story still supplies the mismatch as machine-readable evidence."""
    path = entry / "cases.py"
    path.write_text(
        path.read_text(encoding="utf-8").replace("owes(dollars(10))", "owes(dollars(9))"),
        encoding="utf-8",
    )
    result = runner.invoke(visuals.export, ["1"])
    assert result.exit_code == 1
    (story,) = json.loads(result.stdout)
    assert not story["passed"]
    check = story["steps"][-1]
    assert not check["passed"] and check["before"] == check["after"]
    assert check["observation"] == {"kind": "Comparison", "expected": -900, "actual": -1000}
    output = entry.parent / "failure.html"
    result = runner.invoke(visuals.export, ["1", "--viewer", str(output)])
    assert result.exit_code == 1 and "FAIL  sample" in result.output
    assert '"actual": -1000' in output.read_text(encoding="utf-8")


def test_visual_source_is_an_exact_id_or_item(runner: CliRunner, entry: Path) -> None:
    """Use one accepted declaration, rejecting ambiguous IDs, partial names and paths."""
    directory = candidates.ROOT.parent / "scenarios" / "payments"
    directory.mkdir(parents=True)
    body = (entry / "cases.py").read_text(encoding="utf-8").replace('"sample"', '"payment.one"')
    (directory / "test_one.py").write_text(body, encoding="utf-8")
    result = runner.invoke(visuals.export, ["payment.one"])
    assert result.exit_code == 0
    assert json.loads(result.stdout)[0]["story_id"] == "payment.one"
    for unknown in ("404", "payment", str(entry / "cases.py")):
        assert runner.invoke(visuals.export, [unknown]).exit_code == 2
    (directory / "test_two.py").write_text(body, encoding="utf-8")
    assert runner.invoke(visuals.export, ["payment.one"]).exit_code == 2


def test_viewer_embeds_one_replay_as_inert_text(runner: CliRunner, entry: Path) -> None:
    """Labels and story text can contain arbitrary markup and template markers."""
    output = entry.parent / "preview.html"
    label = "</template><script>example()</script> & <!-- evidence -->"
    args = ["001", "--viewer", str(output), "--label", label]
    with patch.object(replay, "run", wraps=replay.run) as run:
        result = runner.invoke(visuals.export, args)
    assert result.exit_code == 0 and "PASS  sample" in result.output
    run.assert_called_once()
    html = output.read_text(encoding="utf-8")
    assert html.count("<script>") == 1
    data = html.split('<template id="evidence">')[1].split("</template>")[0]
    payload = json.loads(unescape(data))
    assert payload["labels"] == [label]
    assert payload["stories"] == json.loads(runner.invoke(visuals.export, ["001"]).stdout)
    assert "/* scripts */" not in html and "/* styles */" not in html
    assert runner.invoke(visuals.export, args).exit_code == 1
    assert output.read_text(encoding="utf-8") == html


def test_viewer_rejects_incomplete_or_oversize_evidence(entry: Path) -> None:
    """Leave no partial output for a later review to mistake for a complete story."""
    story = visuals.capture(replay.run_cases(candidates.catalog()[0], set())[0])
    with pytest.raises(ValueError, match="at least one replay"):
        viewer.render("001", [])
    with pytest.raises(ValueError, match="starting Circle"):
        viewer.render("001", [{**story, "initial": []}])
    with pytest.raises(ValueError, match="nonempty title"):
        viewer.render("001", [story], title=" ")
    with pytest.raises(ValueError, match="one nonempty label"):
        viewer.render("001", [story, story], labels=("only one",))
    with pytest.raises(ValueError, match="distinct Casebook story ID"):
        viewer.render("001", [story, story])
    with patch.object(viewer, "MAX_BYTES", 100), pytest.raises(ValueError, match="inline limit"):
        viewer.render("001", [story])


def test_viewer_validates_the_focus_against_local_attempts(entry: Path) -> None:
    """A passing comparison is not a second event. A note cannot point outside its case."""
    story = visuals.capture(replay.run_cases(candidates.catalog()[0], set())[0])
    point = viewer.Focus(member_id=2, event=1)
    with pytest.raises(ValueError, match="Unknown focus"):
        viewer.render("001", [story], focus={"missing": point})
    for field, value, error in (
        ("event", 2, "no event"),
        ("event", 0, "no event"),
        ("member_id", 3, "no member"),
        ("group_key", "missing", "no Circle"),
    ):
        with pytest.raises(ValueError, match=error):
            viewer.render("001", [story], focus={"sample": replace(point, **{field: value})})

    for target in ("missing", "sample"):
        note = viewer.Interpretation(
            question="What changed?", explanation="A", takeaway="B", compare_to=target
        )
        with pytest.raises(ValueError, match="different case"):
            viewer.render("001", [story], focus={"sample": replace(point, interpretation=note)})
    with pytest.raises(ValueError, match="question"):
        viewer.Interpretation(question=" ", explanation="A", takeaway="B")


def test_interpretation_is_inert_and_separate_from_the_run(entry: Path) -> None:
    """A note may quote markup. It cannot become a script, a check or an edit."""
    result = replay.run_cases(candidates.catalog()[0], set())[0]
    story = visuals.capture(result)
    text = "</template><script>alert(1)</script> & <!-- evidence -->"
    note = viewer.Interpretation(question="Why?", explanation=text, takeaway="Compare the rows.")
    point = viewer.Focus(member_id=2, event=1, interpretation=note)
    fragment = viewer.render("001", [story], title=text, focus={"sample": point})
    assert fragment.count("<script>") == 1
    data = fragment.split('<template id="evidence">')[1].split("</template>")[0]
    payload = json.loads(unescape(data))
    assert payload["title"] == text
    assert payload["focus"]["sample"]["interpretation"]["explanation"] == text
    assert payload["stories"] == [visuals.capture(result)]
    assert "innerHTML" not in fragment


def test_rent_example_uses_live_corrections_and_keeps_nonmembers_outside() -> None:
    """The same correction occurs two actions later in the October variation."""
    example = viewer.ASSETS.parent / "examples" / "rent.py"
    fragment = run_path(str(example))["rent_replay"]()
    data = fragment.split('<template id="evidence">')[1].split("</template>")[0]
    payload = json.loads(unescape(data))
    stories = payload["stories"]
    points = [payload["focus"][story["story_id"]] for story in stories]
    assert [point["event"] for point in points] == [4, 6, 4]
    assert points[0]["interpretation"]["compare_to"] == stories[1]["story_id"]
    assert points[2]["interpretation"] is None
    balances = []
    for story, point in zip(stories, points, strict=True):
        actions = [s for s in story["steps"] if s["observation"]["kind"] != "Comparison"]
        action = actions[point["event"] - 1]
        edit = action["step"].get("attempt", action["step"])
        assert edit["action"]["kind"] == "CorrectTerms"
        state = story["states"][action["after"]]
        balances.append(state["balances"][str(point["member_id"])])
    assert balances == [-10_000, -85_000, 0]
    rejected = stories[-1]
    attempt = next(s for s in rejected["steps"] if s["step"]["kind"] == "Rejects")
    assert attempt["before"] == attempt["after"]
    assert attempt["participants"]["99"] == "Guest"
    assert all("99" not in state["members"] for state in rejected["states"])


def test_interactive_review_launches_codex_in_exploration(runner: CliRunner, entry: Path) -> None:
    """Use an argument vector and surface a failed Codex launch without recording success."""
    with patch.object(session, "sys") as terminal, patch.object(session.subprocess, "run") as run:
        terminal.stdin.isatty.return_value = terminal.stdout.isatty.return_value = True
        run.return_value.returncode = 7
        result = runner.invoke(cli, ["review", "1"])
    assert result.exit_code == 1 and "status 7" in result.output
    assert run.call_args.args[0][:3] == ["codex", "--sandbox", "workspace-write"]
    assert "REVIEWER.md" in run.call_args.args[0][-1]
    assert run.call_args.kwargs["cwd"] == candidates.ROOT
