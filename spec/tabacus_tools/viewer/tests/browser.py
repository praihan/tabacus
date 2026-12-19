"""Exercise the assembled offline viewer in real Chromium with just viewer-browser."""

import re
from dataclasses import replace
from pathlib import Path

import pytest
from markupsafe import Markup
from playwright.sync_api import Page, expect

from casebook import (
    Fixture,
    GroupedSteps,
    Steps,
    cents,
    circle,
    expense,
    group,
    in_group,
    member,
    named_split,
    scenario,
)
from casebook import expect as check
from casebook.execution import run
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import rent_payment
from tabacus_tools import replay, research, viewer
from tabacus_tools.viewer.examples import rent
from tabacus_tools.viewer.examples.expenses import TITLE as EXPENSE_TITLE
from tabacus_tools.viewer.examples.expenses import expense_story
from tabacus_tools.viewer.examples.settlement import TITLE, settlement_story
from tests.tabacus_tools.helpers import unpaid_rent, verify_rent_pair, verify_story
from tests.tabacus_tools.viewer_samples import NOON, SATURDAY, fees, payments


def _expect_change(page: Page, label: str, before: str, now: str) -> None:
    """Check the visible comparison, including the distinction between old and current."""
    field = page.locator(".member-change .field:visible").filter(
        has=page.get_by_text(label, exact=True)
    )
    expect(field.locator("del")).to_have_text(before)
    expect(field.locator(".reading strong")).to_have_text(now)


def _capture_context(page: Page, previous: object = None) -> None:
    page.evaluate(
        """state => {
            window.openai = {widgetState: state, setWidgetState: async value => window.saved = value};
        }""",
        previous,
    )


@pytest.mark.parametrize("width", [320, 1024])
def test_payment_journey(page: Page, width: int) -> None:
    cases, story = settlement_story()
    page.set_viewport_size({"width": width, "height": 800})
    page.set_content(viewer.render(*cases, title=TITLE, narrative=story))
    page.add_style_tag(content=":root {color-scheme: light dark}")
    page.emulate_media(color_scheme="dark" if width == 320 else "light")
    expect(page.get_by_role("heading", name="Ana owes $10 for coffee")).to_be_visible()
    page.get_by_role("button", name=re.compile("Bo pays$")).click()
    chapter = page.get_by_role("heading", name="Ana’s suggested recipient changes")
    expect(chapter).to_be_visible()
    row = page.get_by_role("table").get_by_role("row").nth(1)
    expect(row).to_contain_text(re.compile("Ana.*Dev.*Cy", re.DOTALL))
    expect(page.get_by_role("table").get_by_role("row").nth(2)).to_contain_text(
        re.compile("Bo.*Cy.*Dev", re.DOTALL)
    )
    expect(row.get_by_role("rowheader")).to_have_css(
        "color", chapter.evaluate("el => getComputedStyle(el).color")
    )
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    inspect = page.get_by_role("button", name="Inspect replay")
    inspect.press("Enter")
    back = page.get_by_role("button", name=re.compile("Return to story"))
    expect(back).to_be_focused()
    facts = page.locator(".app-facts:visible")
    expect(facts).to_contain_text("Pay Cy $10")
    expect(facts).to_contain_text("$10.00")
    change = page.locator(".change:visible")
    expect(change.locator(".byline")).to_have_text("Ana’s story")
    expect(change.locator(".credit")).to_have_text("AI narration")
    expect(change.locator(".story-heading")).to_have_text(story.chapters[1].title)
    expect(change.locator(".reason")).to_have_text(story.chapters[1].narration)
    expect(change.locator(".event-reference")).to_contain_text("Bo paid Cy $10")
    _expect_change(page, "Suggested payment", "Pay Dev $10", "Pay Cy $10")
    balance = change.locator(".field:visible").filter(has_text="Balance")
    expect(balance.locator("strong")).to_have_text("Owes $10")
    expect(balance.locator(".same")).to_contain_text("Unchanged")
    expect(balance.locator("del")).to_have_count(0)
    caption = change.locator(".chapter-caption")
    expect(caption.locator("summary")).to_have_text("Why Cy?")
    caption.locator("summary").press("Enter")
    expect(caption.locator("p")).to_contain_text("Cy has the lower recipient ID")
    page.get_by_role("button", name="Payments", exact=True).click()
    entries = page.locator(".entries:visible")
    expect(entries).to_contain_text("No payments")
    page.get_by_role("button", name="Bo", exact=True).click()
    payment = entries.get_by_text("Bo paid Cy", exact=True)
    expect(payment).to_be_visible()
    payment.click()
    expect(entries.get_by_text("Recorded by Bo", exact=True)).to_be_visible()
    expect(entries).to_contain_text("$10")
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.get_by_role("button", name="Cy", exact=True).click()
    expect(payment).to_be_visible()
    expect(entries.locator("details[open]")).to_have_count(0)
    expect(change.locator(".proof-heading:visible")).to_contain_text("What changed for Cy?")
    _expect_change(page, "Suggested payment", "Collect $20 from Bo", "Collect $10 from Ana")
    _expect_change(page, "Balance", "Collects $20", "Collects $10")
    expect(change.locator(".byline")).to_have_text("Ana’s story")
    expect(change.locator(".reason")).to_have_text(story.chapters[1].narration)
    expect(caption.locator("p")).to_be_visible()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.get_by_role("button", name="Group", exact=True).click()
    expect(change.locator(".proof-heading:visible")).to_have_text("Group suggestions")
    _expect_change(page, "Ana", "Pay Dev $10", "Pay Cy $10")
    _expect_change(page, "Bo", "Pay Cy $20", "Pay Dev $10")
    expect(change.locator(".story-heading")).to_have_text(story.chapters[1].title)
    page.get_by_role("button", name="Ana", exact=True).click()
    expect(payment).not_to_be_visible()
    expect(entries).to_contain_text("No payments")
    page.get_by_role("button", name="Cy", exact=True).click()
    page.get_by_role("button", name=re.compile("Compare with.*Bo pays \\$9")).click()
    expect(page.locator("#compare")).to_be_focused()
    expect(page.locator("#origin")).to_have_text("From “Bo pays” · Ana’s story")
    expect(change.locator(".story-heading")).to_have_text(story.chapters[2].title)
    expect(change.locator(".reason")).to_have_text(story.chapters[2].narration)
    expect(caption.locator("summary")).to_have_text("Why Dev?")
    expect(caption.locator("p")).to_be_hidden()
    expect(page.get_by_role("button", name="Cy", exact=True, pressed=True)).to_be_visible()
    expect(page.get_by_role("button", name="Payments", exact=True, pressed=True)).to_be_visible()
    _expect_change(page, "Balance", "Collects $20", "Collects $11")
    expect(facts).to_contain_text("Collect $11 from Bo")
    page.get_by_role("button", name="Ana", exact=True).click()
    expect(facts).to_contain_text("Pay Dev $10")
    expect(facts).to_contain_text("$10.00")
    expect(
        page.get_by_role("button", pressed=True, name=re.compile("Bo paid Cy \\$9"))
    ).to_be_visible()
    back.press("Enter")
    expect(chapter).to_be_visible()
    expect(inspect).to_be_focused()


def test_plan_change_keeps_split_payments_with_the_correct_sender(page: Page) -> None:
    first, second = member("Alex", id=1), member("Alex", id=2)
    cy, dev = member("Cy", id=3), member("Dev", id=4)

    @scenario(id="test.split", start=circle("Club", members=(first, second, cy, dev)))
    def story() -> Steps:
        """The second Alex takes over both payments from the first."""
        yield first.pays_for("snack", cents(100), on=SATURDAY, split={first: 1}).recorded_by(
            first, at=NOON
        )
        yield (
            expense("lunch")
            .charge(
                cents(2000),
                on=SATURDAY,
                split={first: 1},
                paid_by={dev: cents(1001), cy: cents(999)},
            )
            .recorded_by(dev, at=NOON)
        )
        yield first.pays(second, cents(2000), id="move", on=SATURDAY).recorded_by(first, at=NOON)
        yield check(group.has_payment_count(1))

    result = run(story)
    start = viewer.Chapter(
        result,
        title="Snack",
        narration="A personal bill.",
        at=viewer.Focus(result.attempts[0], member=first),
        visual="plan-change",
    )
    end = replace(start, title="Transfer", at=viewer.Focus(result.attempts[-1], member=second))
    page.set_content(viewer.render(result, narrative=viewer.Narrative(chapters=(start, end))))
    expect(page.get_by_text("No payments suggested", exact=True)).to_be_visible()
    page.locator("#next").click()
    rows = page.locator(".plan-change tbody tr")
    expect(rows).to_have_count(2)
    for i, member_id in enumerate((first.id, second.id)):
        row = rows.nth(i)
        expect(row.get_by_role("rowheader")).to_have_accessible_name(f"Alex (ID {member_id})")
        cells = row.locator("td")
        expect(cells.nth(1 - i)).to_have_text("None")
        expect(cells.nth(i).locator(".destination")).to_have_text(
            [re.compile(r"Cy.*\$9\.99"), re.compile(r"Dev.*\$10\.01")]
        )
    page.locator("#inspect").click()
    both = "Pay Cy $9.99 Pay Dev $10.01"
    _expect_change(page, "Suggested payment", "None", both)
    page.get_by_role("button", name="Group", exact=True).click()
    _expect_change(page, "Alex (ID 1)", both, "None")
    _expect_change(page, "Alex (ID 2)", "None", both)


@pytest.mark.parametrize("width", [320, 1024])
def test_expense_correction_journey(page: Page, width: int) -> None:
    page.set_viewport_size({"width": width, "height": 800})
    page.set_content(viewer.render(expense_story(), title=EXPENSE_TITLE))
    page.add_style_tag(content=":root {color-scheme: light dark}")
    page.emulate_media(color_scheme="dark" if width == 320 else "light")
    entries = page.locator(".entries:visible")
    rows = entries.locator("details:visible")
    facts = page.locator(".app-facts:visible")
    events = page.locator(".event")
    shares = rows.locator("summary .key")
    corrected = ["Maya $45", "Jo $45", "Maya $30", "Jo $30", "Maya $15", "Jo $15"]
    expect(page.get_by_role("button", name="Jo", exact=True, pressed=True)).to_be_visible()
    expect(facts).to_contain_text("Pay Maya $25")
    expect(rows.locator("summary > span:first-child strong")).to_have_text(
        ["Electricity", "Internet", "Groceries"]
    )
    expect(shares).to_have_text(corrected)
    change = page.locator(".change:visible")
    expect(change.locator(".story-heading")).to_contain_text("Maya corrected the Utilities split")
    expect(change.locator(".casebook")).to_contain_text("Jo’s $65 payment still counts.")
    expect(change.locator(".reason")).to_be_hidden()
    expenses = page.locator('.entries[data-section="expenses"]')
    expect(expenses).to_have_count(1)
    expect(expenses.locator("details")).to_have_count(5)
    expect(expenses.locator('details[data-until="6"]')).to_have_count(2)
    expect(rows.first).to_have_css("border-top-width", "0px")
    _expect_change(page, "Electricity share", "$30", "$45")
    _expect_change(page, "Internet share", "$20", "$30")
    _expect_change(page, "Balance", "Settled", "Owes $25")
    expect(change.get_by_text("Groceries share")).to_have_count(0)
    rows.first.locator("summary").press("Enter")
    detail = entries.locator(".item-detail:visible")
    expect(detail).to_contain_text("Utilities")
    personal = detail.locator(".across:visible").filter(has_text="Your share")
    expect(personal.locator("span:visible")).to_have_text(["Your share", "$45"])
    expect(detail.get_by_text("Your share", exact=True)).to_have_count(1)
    expect(detail.get_by_role("rowheader")).to_have_text(["Maya", "Jo"])
    expect(detail).to_contain_text("Maya × 1 · Jo × 1")
    expect(detail.get_by_role("rowheader").first).to_have_css(
        "color", page.locator("h1").evaluate("el => getComputedStyle(el).color")
    )
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    events.nth(5).click()
    expect(facts).to_contain_text("$0.00")
    expect(change.locator(".casebook")).to_be_hidden()
    _expect_change(page, "Balance", "Owes $65", "Settled")
    expect(detail).to_have_count(0)
    expect(shares).to_have_text(["Maya $60", "Jo $30", "Maya $40", "Jo $20", "Maya $15", "Jo $15"])
    rows.first.locator("summary").click()
    expect(personal.locator("span:visible")).to_have_text(["Your share", "$30"])
    expect(detail).to_contain_text("Maya × 2 · Jo × 1")
    page.get_by_role("button", name="Maya", exact=True).click()
    expect(detail).to_have_count(0)
    rows.first.locator("summary").click()
    expect(personal.locator("span:visible")).to_have_text(["Your share", "$60"])
    page.get_by_role("button", name="Group", exact=True).click()
    rows.first.locator("summary").click()
    expect(detail).to_be_visible()
    expect(personal).to_have_count(0)

    events.nth(3).click()
    expect(change.locator(".story-heading")).to_have_text("Maya paid $60 for Internet")
    _expect_change(page, "Jo", "Pay Maya $30", "Pay Maya $50")

    events.nth(2).click()
    expect(rows).to_have_count(1)
    expect(shares).to_have_text(["Maya $60", "Jo $30"])
    events.nth(1).click()
    expect(rows).to_have_count(0)
    expect(entries.get_by_text("No expenses")).to_be_visible()
    page.get_by_role("button", name="Payments", exact=True).click()
    expect(entries.get_by_text("No payments")).to_be_visible()
    for event in (5, 6):
        events.nth(event).click()
        expect(rows).to_have_count(1)
        expect(rows.locator("summary")).to_contain_text("Jo paid Maya")
        expect(rows.locator("summary")).to_contain_text("$65")
    page.get_by_role("button", name="Expenses", exact=True).click()
    expect(shares).to_have_text(corrected)
    rows.last.locator("summary").click()
    expect(detail).to_contain_text("Maya × 1 · Jo × 1")
    expect(detail).to_contain_text("One-off")
    _expect_change(page, "Jo", "None", "Pay Maya $25")


def test_splits_and_members_follow_the_selected_snapshot(page: Page) -> None:
    page.set_viewport_size({"width": 320, "height": 850})
    page.set_content(viewer.render(expense_story(), title=EXPENSE_TITLE))
    events = page.locator(".event")
    rows = page.locator(".entries:visible details:visible")
    page.get_by_role("button", name="Splits", exact=True).click()
    expect(rows).to_have_count(1)
    expect(rows.locator(".key")).to_have_text(["Maya 50%", "Jo 50%"])
    rows.locator("summary").click()
    expect(rows.locator(".item-detail")).to_contain_text("Electricity, Internet")
    expect(rows.locator(".item-detail")).not_to_contain_text("Groceries")
    events.nth(2).click()
    expect(rows.locator(".key")).to_have_text(["Maya 66.7%", "Jo 33.3%"])
    rows.locator("summary").click()
    expect(rows.locator(".item-detail")).to_contain_text("Electricity")
    expect(rows.locator(".item-detail")).not_to_contain_text("Internet")
    events.nth(1).click()
    rows.locator("summary").click()
    expect(rows.get_by_text("No expenses yet")).to_be_visible()
    events.nth(6).click()
    page.get_by_role("button", name="Members", exact=True).click()
    expect(rows).to_have_count(2)
    jo_row = rows.filter(has=page.locator("summary", has_text="Jo"))
    expect(jo_row.get_by_text("You", exact=True)).to_be_visible()
    jo_row.locator("summary").click()
    expect(jo_row.locator(".item-detail:visible")).to_have_text(
        "Paid for expenses $0 Share of expenses $90 Sent to members $65 "
        "Received from members $0 Suggestion Pay Maya $25",
        use_inner_text=True,
    )
    page.get_by_role("button", name="Maya", exact=True).click()
    expect(rows).to_have_count(2)
    expect(rows.first.get_by_text("You", exact=True)).to_be_visible()
    expect(jo_row.get_by_text("You", exact=True)).to_be_hidden()
    events.nth(5).click()
    expect(rows.locator("summary > strong:visible")).to_have_text(["Settled", "Settled"])
    page.get_by_role("button", name="Group", exact=True).click()
    expect(rows.get_by_text("You", exact=True).filter(visible=True)).to_have_count(0)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def test_member_balance_details_and_header_share_event_ranges(page: Page) -> None:
    page.set_content(viewer.render(fees(6)))
    page.get_by_role("button", name="Members", exact=True).click()
    events = page.locator(".event")
    rows = page.locator('.entries[data-section="members"] details')
    expect(rows).to_have_count(7)  # One row per member across the whole replay.
    member = rows.filter(has=page.locator('[data-for="m2"]'))
    header = page.locator(".app-facts:visible")
    # B settles at event 8 and stays settled through five other people's payments.
    shared = '[data-from="8"][data-until="14"]'
    expect(page.locator(f'.app-top [data-for="m2"]{shared}')).to_have_count(1)
    expect(member.locator(f"summary strong{shared}")).to_have_count(1)
    expect(member.locator(f".item-detail{shared}")).to_have_count(1)
    for position, balance, suggestion in [
        (7, "Owes $6", "Pay A $6"),
        (8, "Settled", "None"),
        (13, "Settled", "None"),
        (14, "Owes $4.50", "Pay A $0.72"),
        (10, "Settled", "None"),
    ]:
        events.nth(position).click()
        expect(header).to_have_count(1)
        expect(header).to_contain_text(suggestion)
        expect(rows.filter(visible=True)).to_have_count(7)
        expect(member.locator("summary > strong:visible")).to_have_text(balance)
        expect(member.get_by_text("You", exact=True)).to_be_visible()
        expect(rows.locator(".item-detail:visible")).to_have_count(0)
        member.locator("summary").click()
        expect(member.locator(".item-detail:visible")).to_have_count(1)
    page.get_by_role("button", name="Group", exact=True).click()
    expect(header).to_contain_text("Group expenses")
    expect(header).to_contain_text("$42.00")
    expect(rows.filter(visible=True)).to_have_count(7)
    expect(rows.get_by_text("You", exact=True).filter(visible=True)).to_have_count(0)


def test_members_follow_a_new_recipient_even_when_the_balance_stays_put(page: Page) -> None:
    cases, _ = settlement_story()
    page.set_content(viewer.render(*cases))
    page.get_by_role("button", name="Members", exact=True).click()
    ana = (
        page.locator(".entries:visible details:visible")
        .filter(has_text="Ana")
        .filter(has=page.get_by_text("You", exact=True).filter(visible=True))
    )
    for position, recipient in [(2, "Dev"), (3, "Cy"), (1, "Dev")]:
        page.locator(".event").nth(position).click()
        expect(ana.locator("summary > strong:visible")).to_have_text("Owes $10")
        ana.locator("summary").click()
        expect(ana.locator(".item-detail:visible")).to_contain_text(f"Pay {recipient} $10")
        expect(page.locator(".app-facts:visible")).to_contain_text(f"Pay {recipient} $10")


def test_expense_participation_tracks_recorded_zeros_and_missing_shares(page: Page) -> None:
    payer, first, last, recorder = tuple(member(n, id=i) for i, n in enumerate("ABCD", 1))
    split = named_split("tickets")
    terms = split.definition("weekend")
    ticket = expense(Markup("</template><script>window.injected=true</script>"))

    @scenario(id="test.free", start=circle("Club", members=(payer, first, last, recorder)))
    def story() -> Steps:
        """A correction changes who received a free ticket."""
        yield terms.starts_on(SATURDAY, weights={first: 1}).recorded_by(payer, at=NOON)
        yield ticket.charge(
            cents(0), on=SATURDAY, paid_by={payer: cents(0)}, split=split
        ).recorded_by(recorder, at=NOON)
        yield terms.correct_to({last: 1}).recorded_by(recorder, at=NOON).focus_on(first)
        yield check(
            ticket.has_shares({last: cents(0)}), ticket.has_contributions({payer: cents(0)})
        )

    page.set_content(viewer.render(run(story), title="Tickets"))
    assert page.evaluate("window.injected") is None
    entries = page.locator(".entries:visible")
    row = entries.locator("details:visible")
    expect(entries.get_by_text("No expenses", exact=False)).to_be_visible()
    expect(row).to_have_count(0)
    _expect_change(page, f"{ticket.id} share", "$0", "—")
    page.locator(".event").nth(2).click()
    expect(row.locator("summary strong").first).to_have_text(str(ticket.id))
    expect(row.locator(".key")).to_have_text("B $0")
    expect(entries.locator(".share-bar:visible")).to_have_count(0)
    page.get_by_role("button", name="C", exact=True).click()
    expect(entries.get_by_text("No expenses", exact=False)).to_be_visible()
    expect(row).to_have_count(0)
    page.locator(".event").nth(3).click()
    expect(row.locator(".key")).to_have_text("C $0")
    row.locator("summary").click()
    expect(row.locator(".personal span:visible")).to_have_text(["Your share", "$0"])
    page.get_by_role("button", name="A", exact=True).click()
    row.locator("summary").click()
    expect(row.locator(".allocation td")).to_have_text(["—", "$0", "$0", "—"])
    expect(row.locator(".personal span:visible")).to_have_text(["Your share", "—"])
    page.get_by_role("button", name="D", exact=True).click()
    expect(entries.get_by_text("No expenses", exact=False)).to_be_visible()
    expect(row).to_have_count(0)
    page.get_by_role("button", name="Splits", exact=True).click()
    expect(row).to_have_count(0)
    page.get_by_role("button", name="A", exact=True).click()
    expect(row).to_have_count(0)
    page.get_by_role("button", name="C", exact=True).click()
    expect(row.locator(".key")).to_have_text("C 100%")
    page.locator(".event").nth(2).click()
    expect(row).to_have_count(0)
    page.get_by_role("button", name="Group", exact=True).click()
    expect(row.locator(".key")).to_have_text("B 100%")


def test_preserves_weights_and_display_order_when_amounts_stay_equal(page: Page) -> None:
    ana, bo = member("Ana", id=1), member("Bo", id=2)
    split = named_split("rides")
    terms = split.definition("weekend")
    taxi = expense("taxi")
    half = cents(50)

    @scenario(id="test.weights", start=circle("Club", members=(ana, bo)))
    def story() -> Steps:
        """The original weights return after a correction. Later edits change only the order."""
        yield terms.starts_on(SATURDAY, weights={ana: 1, bo: 1}).recorded_by(ana, at=NOON)
        yield taxi.charge(
            cents(100), on=SATURDAY, paid_by={ana: half, bo: half}, split=split
        ).recorded_by(ana, at=NOON)
        for weights in ({ana: 2, bo: 2}, {ana: 1, bo: 1}, {bo: 1, ana: 1}):
            yield terms.correct_to(weights).recorded_by(ana, at=NOON)
        yield taxi.correct_charge(cents(100), paid_by={bo: half, ana: half}).recorded_by(
            ana, at=NOON
        )
        yield check(taxi.has_shares({ana: half, bo: half}), group.everyone_is_settled())

    page.set_content(viewer.render(run(story), title="Taxi"))
    row = page.locator(".entries details:visible")
    for event, weights in [
        (6, "Bo × 1 · Ana × 1"),
        (5, "Bo × 1 · Ana × 1"),
        (2, "Ana × 1 · Bo × 1"),
        (3, "Ana × 2 · Bo × 2"),
        (4, "Ana × 1 · Bo × 1"),
    ]:
        page.locator(".event").nth(event).click()
        expect(row).to_have_count(1)
        payers = "Bo, Ana" if event == 6 else "Ana, Bo"
        expect(row.locator("summary")).to_contain_text(f"Paid by {payers}")
        shares = ["Ana $0.50", "Bo $0.50"]
        expect(row.locator(".key")).to_have_text(shares[::-1] if event >= 5 else shares)
        row.locator("summary").click()
        expect(row.locator(".item-detail")).to_contain_text(weights)


def test_a_correction_can_change_both_the_share_and_payment_direction(page: Page) -> None:
    split = named_split("tickets")
    terms = split.definition("weekend")

    @scenario(id="test.reverse", start=circle("Home", members=(maya, jo)))
    def story() -> Steps:
        """Jo has sent more than her original share and less than her corrected share."""
        yield terms.starts_on(SATURDAY, weights={maya: 1, jo: 1}).recorded_by(maya, at=NOON)
        yield maya.pays_for("train", cents(1000), on=SATURDAY, split=split).recorded_by(
            maya, at=NOON
        )
        yield jo.pays(maya, cents(600), id="cash", on=SATURDAY).recorded_by(jo, at=NOON)
        yield terms.correct_to({maya: 1, jo: 4}).recorded_by(maya, at=NOON).focus_on(jo)
        yield check(jo.owes(cents(200)))

    result = run(story)
    assert result.passed
    page.set_content(viewer.render(result))
    _expect_change(page, "Suggested payment", "Collect $1 from Maya", "Pay Maya $2")
    _expect_change(page, "Train share", "$5", "$8")
    _expect_change(page, "Balance", "Collects $1", "Owes $2")
    page.get_by_role("button", name="Payments", exact=True).click()
    expect(page.locator(".entries:visible summary:visible")).to_contain_text("$6")


def test_rejected_correction_preserves_the_original_contributions(page: Page) -> None:
    (parking,) = replay.run_scenarios(
        "expenses.charge_corrections.multiple_payers_must_cover_increase"
    )
    page.set_content(viewer.render(parking, title="Parking"))
    page.get_by_role("button", name="Jo", exact=True).click()
    expect(page.locator('.entries[data-section="expenses"] details')).to_have_count(2)
    row = page.locator(".entries:visible details:visible")
    for position, charge, paid, share in [(3, "$90", "$70", "$45"), (2, "$80", "$60", "$40")]:
        page.locator(".event").nth(position).click()
        expect(row.locator("summary > strong")).to_have_text(charge)
        row.locator("summary").click()
        expect(row.locator(".allocation tr").filter(has_text="Jo").locator("td")).to_have_text(
            [paid, "—"]
        )
        expect(row.locator(".allocation tr").filter(has_text="Maya").locator("td")).to_have_text(
            ["$20", share]
        )


def test_receipt_shows_prior_and_current_contributions_against_another_run(page: Page) -> None:
    story = "expenses.charge_corrections.multiple_payers_must_cover_increase"
    (current,) = replay.run_scenarios(story)
    (reference,) = replay.run_scenarios(story)
    receipt = viewer.Receipt(
        reference, expense="parking", at=viewer.Focus(reference.attempts[0], member=jo)
    )
    chapter = viewer.Chapter(
        current,
        title="Parking",
        narration="Jo increased the total and her contribution.",
        at=viewer.Focus(current.attempts[-1], member=maya),
        visual=receipt,
    )
    story_view = viewer.Narrative(chapters=(chapter,))
    page.set_content(viewer.render(reference, current, narrative=story_view))
    expect(page.locator(".bill-paper")).to_contain_text("$80")
    expect(page.locator(".bill-entry del")).to_have_text([re.compile(r"Jo.*\$60"), "$80"])
    expect(page.locator(".bill-entry .mismatch")).to_have_text(
        [re.compile(r"Jo.*\$70.*Maya.*\$20"), re.compile(r"\$90")]
    )
    page.locator("#inspect").click()
    expect(page.locator("#variation")).to_have_value("1")
    expect(page.locator(".event[aria-pressed=true] .number")).to_have_text("3")
    expect(page.get_by_role("button", name="Maya", exact=True, pressed=True)).to_be_visible()


def test_chapter_origin_and_current_event_are_separate_in_codex_context(page: Page) -> None:
    cases, story = settlement_story()
    _capture_context(page)
    page.set_content(viewer.render(*cases, source="settlement", title=TITLE, narrative=story))
    assert page.evaluate("window.saved") is None
    page.get_by_role("button", name="Inspect replay").click()
    expect(page.locator(".event[aria-pressed=true]")).to_contain_text("Lunch")
    expect(page.locator(".app-facts:visible")).to_contain_text("Pay Dev $10")
    page.get_by_role("button", name="Group", exact=True).click()
    page.get_by_role("button", name="Payments", exact=True).click()
    entries = page.locator(".entries:visible")
    expect(entries).to_contain_text("No payments")
    page.locator(".event").filter(has_text="Bo paid Cy").click()
    expect(entries.locator("summary")).to_be_visible()
    saved = page.evaluate("window.saved")
    assert set(saved) == {"modelContent"}
    expected = {
        "source": "settlement",
        "story": cases[0].run.story_id,
        "chapter": "Two bills",
        "mode": "Replay",
        "case": "Bo pays $10",
        "circle": "Club",
        "event": 3,
        "action": "Bo paid Cy $10",
        "subject": "Ana",
        "narration": "Bo pays",
        "member": "Group",
        "section": "payments",
    }
    assert expected.items() <= saved["modelContent"].items()
    change = page.locator(".change:visible")
    expect(change.locator(".story-heading")).to_have_text(story.chapters[1].title)
    change.locator(".chapter-caption summary").click()
    page.get_by_role("button", name=re.compile("Starting balances")).click()
    expect(change.locator(".story-heading")).to_have_text("Starting balances")
    expect(change.locator(".reason, .chapter-caption").filter(visible=True)).to_have_count(0)
    current = page.evaluate("window.saved.modelContent")
    assert current["event"] == 0
    assert current["narration"] is None and current["subject"] is None
    expect(entries.locator("summary")).to_be_hidden()
    page.get_by_role("button", name="Expenses", exact=True).click()
    expect(entries).to_contain_text("No expenses")
    expect(page.locator(".app-facts:visible")).to_contain_text("$0.00")
    page.locator(".event").last.click()
    expect(change.locator(".chapter-caption p")).to_be_hidden()
    page.get_by_role("button", name=re.compile("Return to story")).click()
    expect(page.get_by_role("heading", name="Ana owes $10 for coffee")).to_be_visible()
    current = page.evaluate("window.saved.modelContent")
    assert current["mode"] == "Story" and current["chapter"] == "Two bills"
    assert current["member"] == "Ana" and current["event"] == 2 and current["section"] is None


def test_handles_large_ids_a_third_party_recorder_and_untrusted_text(page: Page) -> None:
    a, b = member("Alex", id=2**53), member("Alex", id=2**53 + 1)
    recorder = member("Sam", id=2**60)
    hostile = Markup("</template><script>window.injected = true</script>")

    @scenario(id="test.recorder", start=circle("Club", members=(a, b, recorder)))
    def story() -> Steps:
        """Sam records a payment between two people called Alex."""
        yield a.pays(b, cents(123), on=SATURDAY, id="test").recorded_by(recorder, at=NOON)
        yield check(group.has_payment_count(1))

    _capture_context(page)
    page.set_content(viewer.render(run(story), title=hostile))
    assert page.evaluate("window.injected") is None
    expect(page.get_by_role("heading", name=str(hostile))).to_be_visible()
    entries = page.locator(".entries:visible")
    for person in (a, b):
        page.get_by_role("button", name=f"Alex (ID {person.id})", exact=True).click()
        expect(entries.locator("summary")).to_be_visible()
        expect(page.locator(".proof-heading:visible")).to_contain_text(f"Alex (ID {person.id})")
        current = page.evaluate("window.saved.modelContent")
        assert current["member"] == "Alex" and current["memberId"] == str(person.id)
        assert current["group"] is None and current["circle"] == "Club"
    entries.locator("summary").click()
    expect(entries.get_by_text("Recorded by Sam")).to_be_visible()
    page.get_by_role("button", name="Sam", exact=True).click()
    expect(entries.locator("summary")).to_be_hidden()
    expect(entries.get_by_text(re.compile("No payments"))).to_be_visible()


def test_stress_inputs_keep_order_and_one_header_visible(page: Page) -> None:
    page.set_content(viewer.render(payments(), title="Payments"))
    rows = page.locator(".entries details:visible")
    expect(rows).to_have_count(78)
    rows.first.locator("summary").click()
    expect(rows.first.get_by_text("78", exact=True)).to_be_visible()
    page.locator(".event").nth(3).click()
    expect(rows).to_have_count(3)
    rows.last.locator("summary").click()
    expect(rows.last.get_by_text("76", exact=True)).to_be_visible()

    page.goto("about:blank")
    page.set_content(viewer.render(fees(6), fees(5), title="Fees"))
    shares = page.locator(".field-label:visible").filter(has_text=re.compile(" share$"))
    expect(shares).to_have_count(6)
    page.get_by_role("combobox").select_option(index=1)
    expect(shares).to_have_count(5)
    expect(rows.locator(".key").filter(has_text=re.compile("^B "))).to_have_text(
        ["B $1.75"] * 5 + ["B $1"]
    )
    page.get_by_role("button", name="Payments", exact=True).click()
    page.get_by_role("button", name="A", exact=True).click()
    expect(page.locator(".app-facts:visible")).to_have_count(1)
    expect(rows).to_have_count(6)
    page.get_by_role("button", name="B", exact=True).click()
    expect(rows).to_have_count(1)
    page.get_by_role("combobox").select_option(index=0)
    expect(rows).to_have_count(1)
    expect(rows.first.locator("summary")).to_contain_text("B paid A")


def test_assessment_keeps_its_own_text_at_a_shared_event(page: Page) -> None:
    cases, story = settlement_story()
    page.set_content(viewer.render(*cases, title=TITLE, narrative=story))
    page.get_by_role("button", name="Assessment", exact=True).click()
    page.get_by_role("button", name="Inspect replay").click()
    change = page.locator(".change:visible")
    expect(change.locator(".credit")).to_have_text("AI assessment")
    expect(change.locator(".story-heading")).to_have_text(story.chapters[-1].title)
    expect(change.locator(".reason")).to_have_text(story.chapters[-1].narration)
    group = page.get_by_role("button", name="Group", exact=True)
    group.click()
    compare = page.get_by_role("button", name=re.compile("Compare with"))
    compare.click()
    expect(group).to_have_attribute("aria-pressed", "true")
    expect(change.locator(".story-heading")).to_have_text(story.chapters[2].title)
    compare.click()
    expect(change.locator(".story-heading")).to_have_text(story.chapters[-1].title)
    page.get_by_role("button", name=re.compile("Return to story")).click()
    expect(page.locator("#chapter-title")).to_have_text(story.chapters[-1].title)
    page.get_by_role("button", name=re.compile("Start over")).click()
    expect(page.get_by_role("heading", name="Ana owes $10 for coffee")).to_be_visible()


def test_unmarked_replay_opens_at_ending_in_each_circle(page: Page) -> None:
    (paint,) = replay.run_scenarios("groups.same_expense_id_in_two_circles")
    page.set_content(viewer.render(paint))
    group = page.get_by_role("button", name="Group", exact=True, pressed=True)
    expect(group).to_be_visible()
    expect(page.locator(".event[aria-pressed=true]")).to_contain_text("corrected Paint")
    page.get_by_role("button", name="Jo", exact=True).click()
    page.get_by_role("combobox", name="Circle").select_option(index=1)
    expect(page.locator("#circle")).to_be_focused()
    expect(group).to_be_visible()
    expect(page.locator(".event[aria-pressed=true]")).to_contain_text("$50")


def test_verified_chapter_preserves_both_review_focuses_and_comparison_links(
    page: Page, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(research, "ROOT", tmp_path)
    checked = verify_rent_pair(tmp_path / "findings")
    example, _ = checked.for_review().runs
    note = "Jo’s share rose. Her payment stands."
    paid = viewer.Chapter(
        example,
        title="Payment",
        narration="Jo pays Maya.",
        at=viewer.Focus(example.recorded_step(rent_payment), member=maya),
        visual="payments",
    )
    story = viewer.Narrative(chapters=(paid,), headline="Rent </template> & <!-- chapters -->")
    page.set_content(viewer.render_finding(checked, example_note=note, narrative=story))
    expect(page.locator("#headline")).to_have_text("Rent </template> & <!-- chapters -->")
    page.locator("#inspect").click()
    expect(page.locator("#variation option")).to_have_text(["Example", "Control"])
    position = page.locator(".event[aria-pressed=true] .number")
    expect(position).to_have_text("3")
    expect(page.get_by_role("button", name="Maya", exact=True, pressed=True)).to_be_visible()
    expect(page.locator(".direct-note:visible, #compare:visible")).to_have_count(0)
    page.locator(".event").nth(4).click()
    direct_note = page.locator(".direct-note:visible")
    expect(direct_note.locator("summary")).to_have_text("About Jo · AI note")
    direct_note.locator("summary").press("Enter")
    expect(direct_note.get_by_text(note)).to_be_visible()
    expect(page.locator(".change:visible .reason")).to_be_hidden()
    compare = page.locator("#compare:visible")
    expect(compare).to_contain_text("Control")
    compare.click()
    expect(position).to_have_text("6")
    expect(direct_note).to_have_count(0)
    expect(page.get_by_role("button", name="Maya", exact=True, pressed=True)).to_be_visible()
    expect(compare).to_contain_text("Example")
    compare.click()
    expect(position).to_have_text("4")
    expect(page.get_by_role("button", name="Maya", exact=True, pressed=True)).to_be_visible()
    page.locator("#return").click()
    expect(page.locator("#chapter-title")).to_have_text("Payment")


def test_finding_failure_opens_at_failed_check(
    page: Page, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(research, "ROOT", tmp_path)
    checked = verify_story(tmp_path / "findings", unpaid_rent)
    _capture_context(page)
    page.set_content(viewer.render_finding(checked, example_note="Should not appear"))
    expect(page.get_by_role("alert")).to_contain_text("Replay stopped")
    page.get_by_text("Debug toolbox", exact=True).click()
    expect(page.locator("#checks")).to_be_visible()
    expect(page.locator("#checks .check:visible").filter(has_text="Failed")).to_contain_text("$400")
    expect(page.locator(".direct-note, #reader")).to_have_count(0)
    page.get_by_role("button", name="Jo", exact=True).click()
    assert page.evaluate("window.saved.modelContent.source") == "finding/example"


def test_direct_replay_reopens_at_the_focus_without_restoring_interactions(page: Page) -> None:
    (run,) = replay.run_scenarios("splits.correct_settled_rent")
    fragment = viewer.render(run)
    _capture_context(page)
    page.set_content(fragment)
    assert page.evaluate("window.saved") is None
    expect(page.get_by_role("button", name="Jo", exact=True, pressed=True)).to_be_visible()
    expect(page.locator(".event[aria-pressed=true] .number")).to_have_text("4")
    expect(page.locator(".direct-note:visible, #compare:visible")).to_have_count(0)
    page.get_by_role("button", name="Maya", exact=True).click()
    page.locator(".event").first.click()
    page.locator(".show-detail").first.click()
    saved = page.evaluate("window.saved")
    assert set(saved) == {"modelContent"}
    assert saved["modelContent"]["member"] == "Maya"
    assert saved["modelContent"]["event"] == 0
    assert saved["modelContent"]["chapter"] is None

    page.goto("about:blank")
    _capture_context(page, saved)
    page.set_content(fragment)
    expect(page.get_by_role("button", name="Jo", exact=True, pressed=True)).to_be_visible()
    expect(page.locator(".event[aria-pressed=true] .number")).to_have_text("4")
    expect(page.locator(".receipt").first).to_be_hidden()
    assert page.evaluate("window.saved") is None


def test_opens_the_failing_circle_even_before_its_first_edit(page: Page) -> None:
    @scenario(
        id="test.missing",
        start={
            "home": circle("Home", members=(maya, jo)),
            "studio": circle("Studio", members=(maya, jo)),
        },
    )
    def story() -> GroupedSteps:
        """A missing bill differs from an existing bill with a zero share."""
        yield in_group("studio")(check(expense("paint").has_shares({jo: cents(0)})))

    page.set_content(viewer.render(run(story)))
    expect(page.get_by_role("alert")).to_contain_text("Studio")
    expect(page.locator(".event[aria-pressed=true]")).to_contain_text("Starting balances")
    expect(page.locator(".event .reject")).to_have_text("Failed check")
    page.locator("#inspector summary").click()
    observed = page.locator("#checks .check:visible")
    expect(observed).to_contain_text("Expected · Jo · $0")
    expect(observed).to_contain_text("Observed · No record for")
    page.locator("#circle").select_option(index=0)
    expect(page.locator("#inspector summary")).to_contain_text("No checks")


def test_reports_the_fixture_that_failed_before_the_scenario(page: Page) -> None:
    payment = jo.pays(jo, cents(500), id="cash", on=SATURDAY).recorded_by(jo, at=NOON)
    setup = Fixture(
        id="fixture.trial",
        title="Rejected payment",
        start=circle("Home", members=(maya, jo)),
        steps=(payment,),
    )

    @scenario(id="test.trial", start=setup)
    def story() -> Steps:
        """Setup stops before the first check."""
        yield check(group.everyone_is_settled())

    page.set_content(viewer.render(run(story)))
    selected = page.locator(".event[aria-pressed=true]")
    for text in ("Rejected", "Setup", "Failed check"):
        expect(selected).to_contain_text(text)
    page.locator("#inspector summary").click()
    result = page.locator("#checks .check:visible")
    expect(result).to_contain_text("Setup · fixture.trial · step 1")
    expect(result).to_contain_text("Expected · Acceptance")
    expect(result).to_contain_text("Observed · Rejection · A payment needs two distinct members.")


def test_shows_an_accepted_trial_without_booking_it(page: Page) -> None:
    @scenario(id="test.trial", start=circle("Home", members=(maya, jo)))
    def story() -> Steps:
        """A valid payment unexpectedly succeeds during the trial."""
        payment = jo.pays(maya, cents(500), id="cash", on=SATURDAY).recorded_by(jo, at=NOON)
        yield payment.expect_rejection(because="Expected a refusal.")

    page.set_content(viewer.render(run(story)))
    expect(page.locator(".event[aria-pressed=true]")).to_contain_text("Trial only")
    expect(page.locator(".app-facts:visible")).to_contain_text("$0.00")
    expect(page.locator(".entries:visible")).to_contain_text("No payments")
    page.locator(".show-detail").click()
    expect(page.locator(".receipt:visible")).to_contain_text("never committed")
    page.locator("#inspector summary").click()
    result = page.locator("#checks .check:visible")
    expect(result).to_contain_text("Expected · Rejection · Expected a refusal.")
    expect(result).to_contain_text("Observed · Accepted during the trial")


def test_receipts_stay_at_entry_and_rejected_terms_stay_out_of_the_ledger(page: Page) -> None:
    page.set_content(viewer.render(*rent.rent_cases(), title=rent.TITLE))
    expect(page.locator(".app-facts:visible")).to_contain_text("Pay Maya $100")
    buttons = page.locator(".show-detail")
    buttons.nth(1).press("Enter")
    expect(buttons.nth(1)).to_be_focused()
    expect(page.locator(".receipt:visible .allocation")).to_contain_text("$400")
    expect(page.locator(".entries:visible .key:visible")).to_have_text(["Maya $500", "Jo $500"])
    buttons.nth(3).click()
    expect(page.locator(".receipt:visible")).to_have_count(2)
    expect(page.locator(".event[aria-pressed=true] .number")).to_have_text("4")
    page.locator(".event").nth(3).click()
    expect(page.locator(".receipt:visible")).to_have_count(2)
    expect(page.locator(".app-facts:visible")).to_contain_text("$0.00")
    page.locator(".event").nth(4).click()
    page.get_by_role("combobox", name="Case").select_option(index=2)
    expect(page.locator(".change:visible")).to_contain_text("Edit rejected")
    page.get_by_role("button", name="Splits", exact=True).click()
    expect(page.locator(".entries:visible .key:visible")).to_have_text(["Maya 60%", "Jo 40%"])
    buttons.last.click()
    expect(page.locator(".receipt:visible")).to_contain_text("Guest")
    expect(page.locator(".receipt:visible")).to_contain_text("Attempted change")
    expect(page.locator(".receipt:visible")).to_contain_text("Every split participant")
    page.locator("#inspector summary").click()
    expect(page.locator("#checks .check:visible").first).to_contain_text("Rejected as expected")


def test_receipt_chapter_and_two_subjects_at_one_unmarked_event(page: Page) -> None:
    (paint,) = replay.run_scenarios("groups.same_expense_id_in_two_circles")
    first, studio, corrected = paint.attempts
    reference = viewer.Receipt(paint, expense="paint", at=viewer.Focus(corrected, member=jo))
    chapter = viewer.Chapter(
        paint,
        at=viewer.Focus(first, member=maya),
        title="Original",
        narration="Maya paid.",
        visual=reference,
    )
    other = replace(
        chapter, title="Jo's account", at=viewer.Focus(first, member=jo), visual="account"
    )
    third = replace(chapter, title="Studio", at=viewer.Focus(studio, member=maya), visual="members")
    story = viewer.Narrative(chapters=(chapter, other, third))
    page.set_viewport_size({"width": 320, "height": 850})
    page.set_content(viewer.render(paint, narrative=story))
    page.add_style_tag(content=":root {color-scheme: light dark}")
    page.emulate_media(color_scheme="dark")
    expect(page.locator(".bill-paper")).to_contain_text("$12")
    expect(page.locator(".bill-entry .mismatch")).to_contain_text("$20")
    expect(page.locator(".bill-entry del")).to_have_count(0)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    change = page.locator(".change:visible")
    for origin, subject, other_member in [(chapter, "Maya", "Jo"), (other, "Jo", "Maya")]:
        page.locator("#inspect").click()
        expect(page.locator(".event[aria-pressed=true] .number")).to_have_text("1")
        expect(page.get_by_role("button", name=subject, exact=True, pressed=True)).to_be_visible()
        page.get_by_role("button", name=other_member, exact=True).click()
        expect(change.locator(".byline")).to_have_text(f"{subject}’s story")
        expect(change.locator(".proof-heading:visible")).to_contain_text(other_member)
        expect(change.locator(".story-heading")).to_have_text(origin.title)
        page.locator(".event").last.click()
        expect(page.locator(".app-facts:visible")).to_contain_text("$12.00")
        expect(change.locator(".byline")).to_have_text("Recorded event")
        page.locator(".event").nth(1).click()
        expect(change.locator(".story-heading")).to_have_text(origin.title)
        page.locator("#return").click()
        page.locator("#next").click()
        if subject == "Maya":
            expect(page.locator("#chapter-view .proof")).to_contain_text("Paint share")
            expect(page.locator("#chapter-view .proof")).to_contain_text("—")
            expect(page.locator("#chapter-view .proof")).to_have_css(
                "color",
                page.locator("#chapter-title").evaluate("el => getComputedStyle(el).color"),
            )
    expect(page.locator("#chapter-view details")).to_have_count(2)
    expect(page.locator("#chapter-view details").first).to_contain_text("You")
    page.locator("#inspect").click()
    expect(change.locator(".story-heading")).to_have_text("Studio")
    expect(page.locator(".app-title:visible")).to_have_text("Studio")
    expect(page.locator(".app-facts:visible")).to_contain_text("$50.00")


def test_chapter_overrides_a_direct_note_but_preserves_casebook_commentary(page: Page) -> None:
    result = expense_story()
    chapter = viewer.Chapter(
        result,
        title="Paid",
        narration="Jo already paid.",
        visual="payments",
        at=viewer.Focus(result.attempts[-1], member=maya),
    )
    case = viewer.Case(result, note="The same payment counts toward the revised share.")
    page.set_content(viewer.render(case, narrative=viewer.Narrative(chapters=(chapter,))))
    expect(page.locator(".chapter-balances")).to_contain_text("Owes $25")
    page.locator("#chapter-view summary").click()
    expect(page.locator("#chapter-view .item-detail")).to_contain_text("Recorded by Jo")
    page.locator("#inspect").click()
    expect(page.get_by_role("button", name="Maya", exact=True, pressed=True)).to_be_visible()
    change = page.locator(".change:visible")
    expect(change.locator(".byline")).to_have_text("Maya’s story")
    expect(change.locator(".reason")).to_have_text(chapter.narration)
    expect(change.locator(".direct-note")).to_have_count(0)
    expect(change.locator(".casebook")).to_contain_text("Jo’s $65 payment still counts.")
    expect(page.locator(".app-facts:visible")).to_contain_text("Collect $25 from Jo")
    page.locator("#inspector summary").click()
    expect(page.locator("#checks .check:visible")).to_have_count(6)
    page.locator(".event").nth(5).click()
    expect(page.locator("#checks .check:visible")).to_have_count(4)
    expect(page.locator("#checks .check:visible").first).to_contain_text("Everyone is settled.")
    page.locator("#return").click()
    expect(page.locator("#chapter-view .item-detail")).to_be_visible()
