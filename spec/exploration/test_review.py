"""Exercise the operator commands against a temporary inbox."""

from pathlib import Path
from shutil import copytree
from unittest.mock import patch

import pytest
from click.testing import CliRunner

from exploration import __main__ as commands
from exploration import candidates, replay, session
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
