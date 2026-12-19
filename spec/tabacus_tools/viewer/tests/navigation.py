"""Follow live controls and report selected facts to an optional host."""

import pytest
from playwright.sync_api import Page, expect

from casebook import GroupedSteps, circle, group, in_group, scenario
from casebook import expect as check
from casebook.execution import run
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint
from tabacus_tools import viewer
from tabacus_tools.viewer.examples.settlement import settlement_story
from tests.tabacus_tools.helpers import PAINT_NOTE
from tests.tabacus_tools.viewer_samples import payments


def mount(page: Page, fragment: str, saved: object = None) -> None:
    """Even a host with previous state should see no update on load."""
    page.goto("about:blank")
    page.evaluate(
        """state => {
            window.saves = [];
            window.openai = {widgetState: state, setWidgetState: async value => saves.push(value)};
        }""",
        saved,
    )
    page.set_content(fragment)
    expect(page.locator("#tabacus-replay")).to_be_visible()
    assert page.evaluate("saves.length") == 0


def test_menu_follows_focus_then_ending_or_bounded_local_position(page: Page) -> None:
    short, long = payments(3), payments(6)
    ana, bo = short.initial[None].balances
    a = viewer.Case(short, label="Short", at=viewer.Focus(short.attempts[1], member=ana))
    b = viewer.Case(long, label="Long", at=viewer.Focus(long.attempts[3], member=bo))
    mount(page, viewer.render(a, b))
    menu = page.get_by_role("combobox", name="Case")
    position = page.locator(".event[aria-pressed=true] .number")
    page.get_by_role("button", name="Members").click()
    for start, target in [(2, 4), (0, 0), (1, 1), (3, 6)]:
        page.locator(".event").nth(start).press("Enter")
        menu.select_option(index=1)
        expect(position).to_have_text(str(target))
        expect(page.get_by_role("button", name="Ana", exact=True, pressed=True)).to_be_visible()
        expect(page.get_by_role("button", name="Members", pressed=True)).to_be_visible()
        menu.select_option(index=0)
        expect(position).to_have_text(str(start))
    menu.select_option(index=1)
    page.locator(".event").nth(5).click()
    menu.select_option(index=0)
    expect(position).to_have_text("3")


def test_menu_circle_compare_and_failure_have_distinct_destinations(page: Page) -> None:
    first, other = run(case_two_receipts_named_paint), run(case_two_receipts_named_paint)
    home = viewer.Case(
        first, label="Home", at=viewer.Focus(first.attempts[0], member=jo), compare_to=other
    )
    studio = viewer.Case(
        other, label="Studio", at=viewer.Focus(other.attempts[1], member=maya), compare_to=first
    )

    @scenario(
        id="test.stopped",
        start={
            "home": circle("Home", members=(maya, jo)),
            "studio": circle("Studio", members=(maya, jo)),
        },
    )
    def stopped() -> GroupedSteps:
        """The Studio check fails before its first edit."""
        yield in_group("studio")(check(group.has_payment_count(1)))

    failed = run(stopped)
    mount(page, viewer.render(home, studio, failed))
    menu, circles = page.locator("#variation"), page.locator("#circle")
    page.get_by_role("button", name="Members").click()
    menu.select_option(index=1)
    expect(circles).to_have_value("1")
    expect(page.get_by_role("button", name="Maya", pressed=True)).to_be_visible()
    expect(page.get_by_role("button", name="Members", pressed=True)).to_be_visible()
    circles.select_option(index=0)
    expect(circles).to_be_focused()
    expect(page.locator(".event[aria-pressed=true]")).to_contain_text("corrected Paint")
    circles.select_option(index=1)
    expect(page.get_by_role("button", name="Members", pressed=True)).to_be_visible()
    page.locator("#compare").press("Enter")
    expect(page.locator("#compare")).to_be_focused()
    expect(circles).to_have_value("0")
    expect(page.get_by_role("button", name="Jo", pressed=True)).to_be_visible()
    expect(page.get_by_role("button", name="Expenses", pressed=True)).to_be_visible()
    menu.select_option(index=2)
    expect(circles).to_have_value("1")
    expect(page.locator(".event[aria-pressed=true]")).to_contain_text("Failed expectation")
    expect(page.get_by_role("alert")).to_contain_text("Studio")
    circles.select_option(index=0)
    expect(circles).to_have_value("0")
    mount(page, viewer.render(home, studio, failed), page.evaluate("saves.at(-1)"))
    expect(menu).to_have_value("0")
    expect(circles).to_have_value("0")
    expect(page.locator(".event[aria-pressed=true] .number")).to_have_text("1")


@pytest.mark.parametrize("second_label", [None, "Paint"], ids=["story-title", "same-label"])
def test_comparison_and_follow_ups_distinguish_equal_runs(
    page: Page, second_label: str | None
) -> None:
    first, second = run(case_two_receipts_named_paint), run(case_two_receipts_named_paint)
    home = viewer.Case(
        first,
        label="Paint",
        at=viewer.Focus(first.attempts[2], member=jo),
        note=PAINT_NOTE,
        compare_to=second,
    )
    studio = viewer.Case(
        second,
        label=second_label,
        at=viewer.Focus(second.attempts[1], member=maya),
        compare_to=first,
    )
    html = viewer.render(home, studio, source="paint")
    mount(page, html)
    menu = page.locator("#variation")
    expect(menu.locator("option")).to_have_text(["Paint", second_label or second.title])
    note = page.locator(".direct-note:visible")
    expect(note).to_have_count(1)
    note.locator("summary").press("Enter")
    expect(note.locator("p")).to_have_text(PAINT_NOTE)
    compare = page.locator("#compare:visible")
    expect(compare).to_contain_text(second_label or second.title)
    compare.click()
    saved = page.evaluate("saves.at(-1)")
    assert set(saved) == {"modelContent"}
    assert saved["modelContent"]["caseIndex"] == 1
    assert saved["modelContent"]["source"] == "paint"
    expect(menu).to_have_value("1")
    expect(page.locator("#circle")).to_have_value("1")
    expect(note).to_have_count(0)
    expect(compare).to_contain_text("Paint")
    compare.click()
    expect(menu).to_have_value("0")
    expect(page.locator("#circle")).to_have_value("0")
    assert page.evaluate("saves.at(-1).modelContent.caseIndex") == 0


def test_broken_chapter_link_is_not_an_inspection(page: Page) -> None:
    cases, story = settlement_story()
    mount(page, viewer.render(*cases, narrative=story))
    # Corrupt the link to a different, otherwise valid event in the same Circle.
    page.locator("#chapter-page template").first.evaluate("t => t.dataset.anchor='0/0/1/m1'")
    page.locator("#inspect").press("Enter")
    expect(page.get_by_role("alert")).to_contain_text("no longer matches")
    expect(page.locator("#chapter-page")).to_be_hidden()
    expect(page.locator("#return")).to_be_hidden()
    expect(page.locator(".event[aria-pressed=true]")).to_contain_text("Bo paid Cy $10")
    assert page.evaluate("saves.at(-1).modelContent.chapter") is None


def test_oversized_or_rejected_reports_do_not_block_browsing(page: Page) -> None:
    result = payments(3)
    # Count UTF-8 bytes even when the number of characters would fit.
    mount(page, viewer.render(result, source="é" * 8200))
    page.locator(".event").nth(1).click()
    expect(page.locator(".entries:visible details:visible")).to_have_count(1)
    assert page.evaluate("saves.length") == 0
    mount(page, viewer.render(result))
    page.evaluate("""() => {window.openai.setWidgetState = async value => {
       saves.push(value);
       throw new Error("Host rejected the report");
    }}""")
    for i in (1, 2, 0):
        page.locator(".event").nth(i).press("Enter")
        expect(page.locator(".entries:visible details:visible")).to_have_count(i)
    assert page.evaluate("saves.length") == 3
