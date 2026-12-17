"""Finding records, discovery and folder transitions."""

from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import pytest

from casebook.execution import run
from scenarios.splits.test_corrections import case_correct_settled_rent
from tabacus_tools import replay, research

from .helpers import rent_folder, rent_record


def test_discovery_reads_only_active_records_without_executing_them(inbox: Path) -> None:
    item = rent_folder(inbox / "rent")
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


def test_finding_name_and_cases_follow_the_record_path(inbox: Path) -> None:
    original = research.read_finding(rent_folder(inbox / "rent"))
    moved = replace(original, path=inbox / "WIP-rent-correction" / "finding.md")
    assert moved.name == "rent-correction"
    assert moved.cases == moved.path.parent / "cases.py"
    assert moved.title == original.title and original.name == "rent"


def test_one_finding_is_independent_of_bad_metadata_and_declarations(inbox: Path) -> None:
    invalid = rent_folder(inbox / "broken", kind="invalid")
    (invalid / "cases.py").write_text("invalid python", encoding="utf8")
    rent_folder(inbox / "rent")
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
    extension = rent_folder(research.reopen("rent"), kind="surprise")
    assert research.complete(extension).finding.kind == "surprise"
    assert research.complete(rent_folder(research.start("bills"))).finding.name == "bills"


def test_live_metadata_is_valid_without_executing_research() -> None:
    with patch.object(replay, "run_path", side_effect=AssertionError):
        research.list_findings()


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
    rent_folder(inbox / "rent", invalid)
    with pytest.raises(ValueError, match=f"finding.md: .*{error}"):
        research.list_findings()


def test_invalid_category_lists_the_allowed_finding_kinds(inbox: Path) -> None:
    rent_folder(inbox / "rent", kind="other")
    with pytest.raises(
        ValueError, match="kind must be one of surprise, ambiguity, contradiction, coverage"
    ):
        research.finding("rent")


def test_invalid_folder_is_reported_without_blocking_other_findings(inbox: Path) -> None:
    rent_folder(inbox / "rent")
    rent_folder(inbox / "bad_name")
    with pytest.raises(ValueError, match="Invalid finding name 'bad_name'"):
        research.list_findings()
    (issue,) = research.verify_all()
    assert issue.name == "bad_name" and issue.kind == "authoring"
    assert research.finding("rent").name == "rent"


def test_shared_brief_includes_every_kind_in_name_order(inbox: Path) -> None:
    rent_folder(inbox / "water", kind="contradiction")
    rent_folder(inbox / "bills", kind="ambiguity")
    rent_folder(inbox / "tickets", kind="surprise")
    rent_folder(inbox / "rent", kind="coverage")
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
    folder = rent_folder(inbox / "rent")
    (folder / "finding.md").write_text(rent_record() + "\n" + body, encoding="utf8")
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
    folder = rent_folder(inbox / "rent")
    header = rent_record().partition("# Rent")[0]
    (folder / "finding.md").write_text(header + body, encoding="utf8")
    with pytest.raises(ValueError, match=error):
        research.read_finding(folder)


@pytest.mark.parametrize("missing", ["kind", "example"])
def test_required_fields_cannot_be_omitted(inbox: Path, missing: str) -> None:
    folder = rent_folder(inbox / "rent")
    lines = [line for line in rent_record().splitlines() if not line.startswith(f"{missing} =")]
    (folder / "finding.md").write_text("\n".join(lines), encoding="utf8")
    with pytest.raises(ValueError, match=missing):
        research.finding("rent")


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


def test_retiring_a_finding_frees_its_name(inbox: Path) -> None:
    live = rent_folder(inbox / "rent")
    live.rename(inbox.parent / "rent")
    with patch.object(Path, "glob", side_effect=AssertionError("scanned other findings")):
        checked = research.complete(rent_folder(research.start("rent"), kind="surprise"))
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
    folder = rent_folder(research.start("rent"))
    for operation in (research.start, research.finding, research.reopen):
        with pytest.raises(ValueError, match="wip- prefix is reserved"):
            operation("wip-rent")
    assert research.unfinished() == [folder]
    assert not research.list_findings()


def test_unexpected_files_block_completion_before_running_stories(inbox: Path) -> None:
    folder = rent_folder(research.start("rent"))
    (folder / "draft.md").write_text("Still editing", encoding="utf8")
    with patch.object(replay, "run_path") as load:
        with pytest.raises(ValueError, match="Unexpected file.*draft.md"):
            research.complete(folder)
        load.assert_not_called()
    assert research.unfinished() == [folder]


def test_only_local_wip_folders_can_be_completed(inbox: Path) -> None:
    for folder in (inbox / "rent", inbox.parent / "WIP-rent"):
        with pytest.raises(ValueError, match="research.start"):
            research.complete(rent_folder(folder))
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
    folder = rent_folder(research.start("rent"))
    (folder / "cases.py").write_text(source, encoding="utf8")
    with pytest.raises(ValueError, match=error):
        research.complete(folder)
    assert research.unfinished() == [folder]
    assert not research.complete(rent_folder(folder)).issues


def test_reopening_withdraws_then_restores_the_same_name_and_notes(inbox: Path) -> None:
    live = rent_folder(inbox / "rent")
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

    checked = research.complete(rent_folder(folder, kind="surprise"))
    assert checked.finding == research.finding("rent")
    assert checked.finding.kind == "surprise"
    assert checked.finding.path.parent == live
    assert (live / "notes.md").read_text() == "Review"
    assert not research.unfinished()


def test_only_explicit_reopen_withdraws_a_completed_finding(inbox: Path) -> None:
    with pytest.raises(ValueError, match="Unknown finding 'rent'"):
        research.reopen("rent")
    live = rent_folder(inbox / "rent")
    with pytest.raises(ValueError, match=r"research\.reopen\('rent'\)"):
        research.start("rent")
    assert live.exists() and not research.unfinished()


def test_conflicting_folders_cannot_overwrite_each_other(inbox: Path) -> None:
    live = rent_folder(inbox / "rent")
    conflict = rent_folder(inbox / "WIP-rent")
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
    folder = rent_folder(research.start("rent"))
    with (
        patch.object(Path, "rename", side_effect=KeyboardInterrupt),
        pytest.raises(KeyboardInterrupt),
    ):
        research.complete(folder)
    assert not research.list_findings()
    assert research.start("rent") == folder
    assert research.complete(folder).finding.name == "rent"
