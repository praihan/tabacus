"""Smoke-test the main offline workflows with just viewer-browser."""

import re
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

from casebook import Steps, cents, circle, day, expense, named_split, payment, scenario
from casebook.execution import run
from scenarios.fixtures.maya_and_jo import jo, maya
from tabacus_tools import research, viewer
from tabacus_tools.viewer.examples.rent import rent_replay
from tabacus_tools.viewer.examples.settlement import TITLE, settlement_story
from tests.tabacus_tools.helpers import unpaid_rent, verify_story
from tests.tabacus_tools.viewer_samples import NOON, SATURDAY, forgiven_payment


def test_inspect_a_story_and_resume_the_same_chapter(page: Page) -> None:
    cases, story = settlement_story()
    page.evaluate("window.openai = {setWidgetState: state => window.saved = state.modelContent}")
    page.set_content(viewer.render(*cases, title=TITLE, narrative=story))
    expect(page.get_by_role("heading", name=story.chapters[0].title)).to_be_visible()
    page.get_by_role("button", name="Next →").click()
    chapter = page.get_by_role("heading", name=story.chapters[1].title)
    expect(chapter).to_be_visible()
    expect(page.get_by_role("row", name=re.compile("Ana"))).to_contain_text(
        re.compile("Dev.*Cy", re.DOTALL)
    )

    page.get_by_role("button", name="Inspect replay").click()
    expect(page.get_by_role("heading", name="Bo paid Cy $10")).to_be_visible()
    expect(page.get_by_text(story.chapters[1].narration, exact=True)).to_be_hidden()
    expect(page.get_by_role("button", name="Ana", pressed=True)).to_be_visible()
    facts = page.locator(".app-facts")
    expect(facts).to_contain_text("Pay Cy $10")
    expect(page.get_by_role("region", name="Event 3")).to_contain_text(
        re.compile(r"Owes \$10\s*· Unchanged")
    )
    page.get_by_role("button", name="Cy", exact=True).click()
    expect(facts).to_contain_text("Collect $10 from Ana")
    assert {
        "mode": "Replay",
        "chapter": "Bo pays",
        "event": 3,
        "member": "Cy",
        "narration": None,
    }.items() <= page.evaluate("window.saved").items()

    page.get_by_role("button", name="Return to story").click()
    expect(chapter).to_be_visible()
    page.get_by_role("button", name="Compare →").click()
    expect(page.get_by_role("heading", name=story.chapters[2].title)).to_be_visible()


def test_compare_rent_corrections_after_payment(page: Page) -> None:
    page.set_content(rent_replay())
    facts = page.locator(".app-facts")
    expect(facts).to_contain_text("Pay Maya $100")

    page.get_by_role("button").filter(has_text="Jo paid Maya $400").click()
    expect(facts).to_contain_text("$0.00")
    page.get_by_role("button", name="Payments", exact=True).click()
    payment = page.locator("summary:visible").filter(has_text="Jo paid Maya")
    expect(payment).to_contain_text("$400")

    page.get_by_role("button", name=re.compile("Review focus")).click()
    expect(payment).to_contain_text("$400")
    expect(facts).to_contain_text("Pay Maya $100")

    # Compare keeps Maya's perspective across the two extra October events.
    page.get_by_role("button", name="Maya", exact=True).click()
    page.get_by_role("button", name=re.compile("Compare with.*October")).click()
    expect(facts).to_contain_text("Collect $850 from Jo")

    # The case menu returns to the selected case's own focus.
    page.get_by_role("combobox", name="Case").select_option(label="Nonmember edit rejected")
    expect(page.get_by_role("button", name="Jo", exact=True, pressed=True)).to_be_visible()
    expect(page.get_by_text("Edit rejected. The ledger is unchanged.")).to_be_visible()
    expect(facts).to_contain_text("$0.00")


def test_inspect_forgiveness_in_history_and_both_accounts(page: Page) -> None:
    page.set_content(viewer.render(forgiven_payment("My treat")))
    page.get_by_role("button", name="Details for Maya forgave Jo $0.50").click()
    receipt = page.locator(".receipt:visible")
    expect(receipt).to_contain_text(re.compile(r"Forgiven by\s*Maya"))
    expect(receipt).to_contain_text("Recorded by Jo")
    expect(receipt).to_contain_text("My treat")

    page.get_by_role("button", name="Payments", exact=True).click()
    page.locator("summary:visible").filter(has_text="Maya forgave Jo").click()
    expect(page.locator(".entries details[open]")).to_contain_text("My treat")

    page.get_by_role("button", name="Members", exact=True).click()
    page.locator("summary:visible").filter(has_text="Jo").click()
    account = page.locator("details[open] dl:visible")
    expect(account).to_contain_text(re.compile(r"Payments made\s*\$4(?![\d.])"))
    expect(account).to_contain_text(re.compile(r"Forgiven by others\s*\$0\.50"))
    page.locator("summary:visible").filter(has_text="Jo").click()
    page.locator("summary:visible").filter(has_text="Maya").click()
    expect(account).to_contain_text(re.compile(r"Forgiven for others\s*\$0\.50"))


def test_revisit_corrected_and_deleted_entries(page: Page) -> None:
    @scenario(id="test.revisit", start=circle("Home", members=(maya, jo)))
    def story() -> Steps:
        """Jo fixes the amount and clears the note before removing the entries."""
        split = named_split("travel")
        terms = split.definition("weekend")
        cash = payment("cash")
        yield terms.starts_on(SATURDAY, weights={jo: 1}).recorded_by(maya, at=NOON)
        yield maya.pays_for("fare", cents(500), on=SATURDAY, split=split).recorded_by(maya, at=NOON)
        yield jo.pays(maya, cents(400), on=SATURDAY, id=cash.id, note="Train").recorded_by(
            maya, at=NOON
        )
        yield (
            cash.correct(applied_amount=cents(500), note=None).recorded_by(jo, at=NOON).focus_on(jo)
        )
        yield terms.correct(on=day("2026-11-06")).recorded_by(jo, at=NOON)
        yield cash.delete().recorded_by(jo, at=NOON)
        yield expense("fare").delete().recorded_by(jo, at=NOON)
        yield terms.delete().recorded_by(jo, at=NOON)

    result = run(story)
    assert result.passed
    page.set_content(viewer.render(result))
    page.get_by_role("button", name="Details for Jo corrected payment Cash to $5").click()
    receipt = page.locator(".receipt:visible")
    expect(receipt).to_contain_text("Originally recorded by Maya")
    expect(receipt).to_contain_text("Corrected by Jo")
    expect(receipt).to_contain_text(
        re.compile(r"Previous payment\s*\$4.*Corrected payment\s*\$5", re.DOTALL)
    )
    page.get_by_role("button", name="Payments", exact=True).click()
    row = page.locator(".entries details:visible")
    expect(row).to_contain_text("Jo paid Maya")
    expect(row).to_contain_text("$5")
    expect(row).not_to_contain_text("Train")
    page.get_by_role("button").filter(has_text="Jo deleted payment Cash").click()
    expect(row).to_have_count(0)
    page.get_by_role("button").filter(has_text="Jo paid Maya $4").click()
    row.locator("summary").click()
    expect(row).to_contain_text("Recorded by Maya")
    expect(row).to_contain_text("Train")
    page.get_by_role("button", name="Expenses", exact=True).click()
    expect(row).to_contain_text("Fare")
    page.get_by_role("button").filter(has_text="Jo deleted expense Fare").click()
    expect(row).to_have_count(0)
    page.get_by_role("button", name="Splits", exact=True).click()
    expect(row).to_contain_text("Effective Nov 6, 2026")
    page.get_by_role("button").filter(has_text="Jo deleted the Travel split").click()
    expect(row).to_have_count(0)


def test_investigate_a_failed_finding(
    page: Page, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(research, "ROOT", tmp_path)
    checked = verify_story(tmp_path / "findings", unpaid_rent)
    page.set_content(viewer.render_finding(checked))
    alert = page.get_by_role("alert")
    expect(alert).to_contain_text("Jo's balance")
    expect(alert).to_contain_text("Expected · Settled")
    expect(alert).to_contain_text("Observed · Owes $400.00")

    page.get_by_role("button", name=re.compile("Starting balances")).click()
    expect(alert).to_be_hidden()
    page.get_by_role("button", name=re.compile("Failed expectation")).click()
    expect(alert).to_be_visible()
