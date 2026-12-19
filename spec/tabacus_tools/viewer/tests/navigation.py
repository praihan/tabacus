"""Follow live controls and untrusted host bookmarks through the rendered walkthrough."""

import json
from dataclasses import replace
from pathlib import Path

import pytest
from playwright.sync_api import Page, expect

from casebook import GroupedSteps, Member, Steps, cents, circle, group, in_group, member, scenario
from casebook import expect as check
from casebook.execution import run
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint
from tabacus_tools import viewer
from tabacus_tools.viewer.examples import rent
from tabacus_tools.viewer.examples.settlement import settlement_story
from tests.tabacus_tools.helpers import PAINT_NOTE
from tests.tabacus_tools.viewer_samples import NOON, SATURDAY, payments


def legacy_bookmark(name: str) -> dict[str, object]:
    """Load privateContent saved by the original viewer in Chromium before the htpy switch."""
    path = Path(__file__).with_name("legacy-bookmarks.json")
    return {"privateContent": json.loads(path.read_text(encoding="utf-8"))[name]}


def mount(page: Page, fragment: str, saved: object = None) -> None:
    """Start in a fresh window. The host echoes every save, including during inspection."""
    page.goto("about:blank")
    page.evaluate(
        """state => {
        window.saves = [];
        window.restore = widgetState => window.dispatchEvent(
            new CustomEvent("openai:set_globals", {detail: {globals: {widgetState}}})
        );
        window.openai = {widgetState: state, setWidgetState: async value => {
            window.saves.push(value);
            // A host may serialize the same fields in another order.
            const echo = structuredClone(value);
            echo.privateContent = Object.fromEntries(Object.entries(echo.privateContent).reverse());
            window.restore(echo);
        }};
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
    expect(menu).to_be_focused()
    expect(circles).to_have_value("0")
    expect(page.get_by_role("button", name="Jo", pressed=True)).to_be_visible()
    expect(page.get_by_role("button", name="Expenses", pressed=True)).to_be_visible()
    menu.select_option(index=2)
    expect(circles).to_have_value("1")
    expect(page.locator(".event[aria-pressed=true]")).to_contain_text("Failed check")
    # The reader can browse the other Circle, but a reload must surface the failure.
    circles.select_option(index=0)
    expect(circles).to_have_value("0")
    saved = page.evaluate("saves.at(-1)")
    mount(page, viewer.render(home, studio, failed), saved)
    expect(menu).to_have_value("2")
    expect(circles).to_have_value("1")
    expect(page.get_by_role("alert")).to_contain_text("Studio")


def test_live_disclosures_survive_receipts_and_reload_without_echoing(page: Page) -> None:
    html = viewer.render(*rent.rent_cases(), source=rent.SOURCE)
    mount(page, html)
    page.locator(".interpret:visible").press("Enter")
    page.locator("#inspector summary").press("Enter")
    page.locator(".entries:visible summary:visible").first.press("Enter")
    buttons = page.locator(".show-detail")
    buttons.nth(1).press("Enter")
    buttons.nth(3).press("Enter")
    expect(buttons.nth(3)).to_be_focused()
    saved = page.evaluate("saves.at(-1)")
    state = saved["privateContent"]
    assert state["expanded"] and state["inspector"] and state["rows"] == [0]
    assert state["disclosed"] == [2, 4]
    assert (
        saved["modelContent"]["event"]
        == page.locator(".event[aria-pressed=true] .action").inner_text()
    )

    mount(page, html, saved)
    expect(page.locator(".receipt:visible")).to_have_count(2)
    expect(page.locator(".receipt:visible .allocation")).to_contain_text("$400")
    expect(page.locator(".note:visible")).to_have_count(1)
    expect(page.locator(".item-detail:visible")).to_have_count(1)
    expect(page.locator("#checks")).to_be_visible()
    for control in (".event", ".people button", "[data-view]"):
        active = page.locator(f"{control}[aria-pressed=true]")
        active.press("Enter")
        expect(active).to_be_focused()
        expect(page.locator(".item-detail:visible")).to_have_count(1)
        expect(page.locator(".note:visible")).to_have_count(1)
        expect(page.locator(".receipt:visible")).to_have_count(2)
    assert page.evaluate("saves.length") == 0
    page.locator(".event").nth(3).press("Enter")
    expect(page.locator(".event").nth(3)).to_be_focused()
    expect(page.locator(".receipt:visible")).to_have_count(2)
    expect(page.locator("#checks .checks:visible")).to_contain_text("Event 3")
    expect(page.locator(".item-detail:visible")).to_have_count(0)
    page.locator(".event").nth(4).click()
    expect(page.locator(".note:visible")).to_have_count(0)
    page.evaluate("state => restore(state)", saved)
    expect(page.locator(".note:visible")).to_have_count(1)
    assert page.evaluate("saves.length") == 2


def test_legacy_rent_bookmark_restores_the_member_and_receipt(page: Page) -> None:
    first, *_ = rent.rent_cases()
    mount(page, viewer.render(first.run), legacy_bookmark("rent"))
    expect(page.get_by_role("button", name="Maya", exact=True, pressed=True)).to_be_visible()
    expect(page.locator(".receipt").first).to_be_visible()
    expect(page.locator(".receipt:visible")).to_have_count(1)


@pytest.mark.parametrize("legacy", [False, True], ids=["earlier-revision", "legacy"])
def test_repeated_older_bookmark_keeps_the_focused_control(page: Page, legacy: bool) -> None:
    cases = rent.rent_cases()
    if legacy:
        # Receipts 4 and 2 were saved in opening order, without a revision or focus member.
        saved = legacy_bookmark("rent_receipts")
    else:
        mount(page, viewer.render(*cases, source=rent.SOURCE, title="Earlier review"))
        page.get_by_role("button", name="Maya", exact=True).click()
        page.locator(".show-detail").nth(3).click()
        page.locator(".show-detail").nth(1).click()
        saved = page.evaluate("saves.at(-1)")

    mount(page, viewer.render(*cases, source=rent.SOURCE, title=rent.TITLE), saved)
    active = page.get_by_role("button", name="Maya", exact=True, pressed=True)
    active.focus()
    expect(page.locator(".receipt:visible")).to_have_count(2 if legacy else 0)
    assert active.evaluate(
        "(button, state) => { restore(state); return button === document.activeElement; }", saved
    )
    assert page.evaluate("saves.length") == 0

    # After the reader moves, that same bookmark is a genuine restore.
    page.locator(".event").first.click()
    page.evaluate("state => restore(state)", saved)
    expect(page.locator(".event[aria-pressed=true] .number")).to_have_text("4")
    expect(active).to_be_visible()
    assert page.evaluate("saves.length") == 1


def test_missing_legacy_details_cannot_disrupt_a_restored_selection(page: Page) -> None:
    cases = rent.rent_cases()
    saved = legacy_bookmark("rent_note")
    mount(page, viewer.render(*cases, source=rent.SOURCE), saved)
    expect(page.locator(".note:visible")).to_have_count(1)

    revised = replace(cases[0], interpretation=None)
    mount(page, viewer.render(revised, *cases[1:], source=rent.SOURCE), saved)
    active = page.locator(".event[aria-pressed=true]")
    active.focus()
    page.evaluate("state => restore(state)", saved)
    expect(active).to_be_focused()

    saved = legacy_bookmark("removed_receipt")
    mount(page, viewer.render(payments(2)), saved)
    expect(active.locator(".number")).to_have_text("1")
    expect(page.locator(".receipt:visible")).to_have_count(0)
    active.focus()
    page.evaluate("state => restore(state)", saved)
    expect(active).to_be_focused()
    assert page.evaluate("saves.length") == 0


def test_replacing_a_bill_keeps_the_view_but_closes_old_details(page: Page) -> None:
    def fragment(bill: str) -> str:
        @scenario(id="test.bill", start=circle("Home", members=(maya, jo)))
        def story() -> Steps:
            """A single bill at the same event number."""
            yield maya.pays_for(bill, cents(1500), on=SATURDAY, split={jo: 1}).recorded_by(
                maya, at=NOON
            )
            yield check(jo.owes(cents(1500)))

        result = run(story)
        at = viewer.Focus(result.attempts[0], member=maya)
        note = viewer.Interpretation(
            question="Who owes Maya?", explanation=f"Jo owes for {bill}.", takeaway="Jo owes $15."
        )
        return viewer.render(viewer.Case(result, at=at, interpretation=note))

    mount(page, fragment("train"))
    page.get_by_role("button", name="Jo", exact=True).click()
    page.locator(".interpret:visible").click()
    page.locator("#inspector summary").click()
    page.locator(".entries:visible summary:visible").click()
    page.locator(".show-detail").click()
    saved = page.evaluate("saves.at(-1)")
    state = saved["privateContent"]
    assert state["disclosed"] == [1] and state["rows"] == [0] and state["expanded"]
    mount(page, fragment("lunch"), saved)
    expect(page.locator(".event[aria-pressed=true]")).to_contain_text("Lunch")
    expect(page.get_by_role("button", name="Jo", exact=True, pressed=True)).to_be_visible()
    expect(page.locator("#checks")).to_be_visible()
    expect(
        page.locator(".receipt:visible, .entries details[open], .change details[open]")
    ).to_have_count(0)
    assert page.evaluate("saves.length") == 0


@pytest.mark.parametrize("width", [320, 1024])
def test_reload_while_inspecting_another_case_and_return_to_the_chapter(
    page: Page, width: int
) -> None:
    cases, story = settlement_story()
    html = viewer.render(*cases, narrative=story)
    page.set_viewport_size({"width": width, "height": 850})
    mount(page, html)
    page.locator("#next").press("Enter")
    page.locator("#inspect").press("Enter")
    expect(page.locator("#return")).to_be_focused()
    page.locator("#compare").press("Enter")
    expect(page.locator(".interpret:visible")).to_be_focused()
    page.get_by_role("button", name="Group", exact=True).click()
    page.get_by_role("button", name="Payments", exact=True).click()
    page.locator(".entries:visible summary:visible").press("Enter")
    page.wait_for_function("saves.at(-1)?.privateContent.replay?.rows.length === 1")
    saved = page.evaluate("saves.at(-1)")
    model = saved["modelContent"]
    assert model["chapter"] == "Bo pays"
    assert model["at"]["story"] == cases[0].run.story_id
    assert model["member"] == "Whole group" and model["section"] == "payments"
    assert model["replay"]["story"] == cases[1].run.story_id
    assert model["replay"]["member"] is None and model["replay"]["event"] == "Bo paid Cy $9"

    mount(page, html, saved)
    page.add_style_tag(content=":root {color-scheme: light dark}")
    page.emulate_media(color_scheme="dark" if width == 320 else "light")
    expect(page.locator("#origin")).to_contain_text("Bo pays")
    expect(page.get_by_role("button", name="Group", pressed=True)).to_be_visible()
    expect(page.locator(".item-detail:visible")).to_contain_text("Recorded by")
    assert page.evaluate("saves.length === 0 && document.documentElement.scrollWidth <= innerWidth")
    page.locator("#return").press("Enter")
    expect(page.locator("#inspect")).to_be_focused()
    expect(page.locator("#chapter-title")).to_have_text("Ana's suggestion switches to Cy")
    returned = page.evaluate("saves.at(-1)")
    assert returned["privateContent"]["replay"] is None
    assert returned["modelContent"]["replay"] is None
    assert returned["modelContent"]["event"] == "Bo paid Cy $10"
    page.locator("#inspect").press("Enter")
    expect(page.locator(".event[aria-pressed=true]")).to_contain_text("Bo paid Cy $10")


def test_legacy_inspection_restarts_the_regenerated_story(page: Page) -> None:
    cases, story = settlement_story()
    mount(page, viewer.render(*cases, narrative=story), legacy_bookmark("inspection"))
    expect(page.locator("#chapter-title")).to_have_text("Ana owes $10 for coffee")
    expect(page.locator("#inspecting")).to_be_hidden()


def test_stale_inspection_keeps_the_valid_chapter(page: Page) -> None:
    cases, story = settlement_story()
    html = viewer.render(*cases, narrative=story)
    mount(page, html)
    page.locator("#next").click()
    page.locator("#inspect").click()
    page.locator("#compare").click()
    saved = page.evaluate("saves.at(-1).privateContent")
    for stale in ({"version": "earlier"}, {"source": "another"}, {"position": -1}):
        state = {**saved, "replay": {**saved["replay"], **stale}}
        mount(page, html, {"privateContent": state})
        expect(page.locator("#chapter-title")).to_have_text("Ana's suggestion switches to Cy")
        expect(page.locator("#inspecting")).to_be_hidden()
        expect(page.locator("#inspect")).to_be_visible()


@pytest.mark.parametrize("second_label", [None, "Paint"], ids=["story-title", "same-label"])
def test_comparison_and_bookmarks_distinguish_equal_runs(
    page: Page, second_label: str | None
) -> None:
    first, second = run(case_two_receipts_named_paint), run(case_two_receipts_named_paint)
    home = viewer.Case(
        first,
        label="Paint",
        at=viewer.Focus(first.attempts[2], member=jo),
        interpretation=PAINT_NOTE,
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
    expect(page.locator(".interpret:visible")).to_contain_text(PAINT_NOTE.question)
    expect(page.locator(".note:visible")).to_have_count(0)
    compare = page.locator("#compare:visible")
    expect(compare).to_contain_text(second_label or second.title)
    compare.click()
    saved = page.evaluate("saves.at(-1)")
    expect(menu).to_have_value("1")
    expect(page.locator("#circle")).to_have_value("1")
    expect(page.locator(".interpret:visible")).to_have_count(0)
    expect(compare).to_contain_text("Paint")
    compare.click()
    expect(menu).to_have_value("0")
    expect(page.locator("#circle")).to_have_value("0")
    assert page.evaluate("saves.at(-1).privateContent.story") != saved["privateContent"]["story"]

    # Only identical ID and label pairs need the occurrence in the original menu.
    if second_label != home.label:
        html = viewer.render(studio, home, source="paint")
    mount(page, html, saved)
    expect(menu).to_have_value("1" if second_label == home.label else "0")
    expect(page.locator("#circle")).to_have_value("1")
    expect(page.get_by_role("button", name="Maya", exact=True, pressed=True)).to_be_visible()


def test_legacy_qualified_keys_survive_reordering_and_removing_a_duplicate(page: Page) -> None:
    original = viewer.Case(run(case_two_receipts_named_paint), label="Original")
    copy = viewer.Case(run(case_two_receipts_named_paint), label="Copy")
    b = payments(4)
    # The old viewer qualified every key when two cases shared a story ID.
    mount(page, viewer.render(original, b, source="review"), legacy_bookmark("qualified_payments"))
    expect(page.locator("#variation")).to_have_value("1")
    expect(page.locator(".event[aria-pressed=true] .number")).to_have_text("1")
    expect(page.get_by_role("button", name="Bo", exact=True, pressed=True)).to_be_visible()
    mount(page, viewer.render(b, original, copy, source="review"), legacy_bookmark("paint_group"))
    expect(page.locator("#variation")).to_have_value("2")
    expect(page.locator("#circle")).to_have_value("1")
    expect(page.get_by_role("button", name="Group", exact=True, pressed=True)).to_be_visible()


def test_default_source_keeps_the_original_ordered_keys_in_a_mixed_menu(page: Page) -> None:
    paint = viewer.Case(run(case_two_receipts_named_paint), label="Paint")
    mount(page, viewer.render(payments(2), paint, payments(4)))
    page.locator("#variation").select_option(index=1)
    saved = page.evaluate("saves.at(-1).privateContent")
    # The unique story keeps its own key. The source still identifies the entire menu.
    assert saved["story"] == paint.run.story_id
    assert saved["source"] == json.dumps(
        [
            '["test.payments", "Payments", 1]',
            '["groups.same_expense_id_in_two_circles", "Paint", 1]',
            '["test.payments", "Payments", 2]',
        ]
    )


def test_replay_identity_survives_reordered_and_repeated_stories(page: Page) -> None:
    original = viewer.Case(run(case_two_receipts_named_paint), label="Original")
    copy = viewer.Case(run(case_two_receipts_named_paint), label="Copy")
    another = viewer.Case(run(case_two_receipts_named_paint), label="Copy")
    b = payments(4)
    source = "review"
    menu = page.locator("#variation")
    mount(page, viewer.render(original, b, source=source))
    menu.select_option(index=1)
    page.locator(".event").nth(1).click()
    saved = page.evaluate("saves.at(-1)")
    # Adding a second A changes how the old public renderer qualifies every story ID.
    html = viewer.render(original, copy, b, source=source)
    mount(page, html, saved)
    expect(menu).to_have_value("2")
    expect(page.locator(".event[aria-pressed=true] .number")).to_have_text("1")
    page.locator(".event").nth(2).click()
    assert page.evaluate("saves.at(-1).privateContent.story") == b.story_id
    menu.select_option(index=1)
    page.locator("#circle").select_option(index=1)
    page.get_by_role("button", name="Group", exact=True).click()
    named = page.evaluate("saves.at(-1)")
    assert named["privateContent"]["group"] == "studio"
    mount(page, viewer.render(b, original, copy, source=source), named)
    expect(menu).to_have_value("2")
    expect(page.locator("#circle")).to_have_value("1")
    expect(page.get_by_role("button", name="Group", pressed=True)).to_be_visible()
    mount(page, viewer.render(copy, another, original, source=source))
    menu.select_option(index=1)
    duplicate = page.evaluate("saves.at(-1)")
    mount(page, viewer.render(original, copy, another, source=source), duplicate)
    expect(menu).to_have_value("2")

    # A legacy bare ID cannot choose between two different Paint stories.
    stale = {**named["privateContent"], "story": copy.run.story_id}
    del stale["label"]
    mount(page, viewer.render(b, copy, original, source=source), {"privateContent": stale})
    expect(menu).to_have_value("0")
    mount(page, viewer.render(original, copy, b, source="another"), saved)
    expect(menu).to_have_value("0")


def test_stale_selection_returns_to_the_matched_case_default(page: Page) -> None:
    short, long = payments(2), payments(4)
    ana, bo = long.initial[None].balances
    target = viewer.Case(long, label="Long", at=viewer.Focus(long.attempts[2], member=ana))
    html = viewer.render(viewer.Case(short, label="Short"), target)
    mount(page, html)
    menu = page.locator("#variation")
    menu.select_option(index=1)
    page.get_by_role("button", name="Bo", exact=True).click()
    page.get_by_role("button", name="Members").click()
    page.locator(".event").first.click()
    saved = page.evaluate("saves.at(-1).privateContent")
    for stale in (
        {"member": {"id": str(bo.id), "name": "Old name"}},
        {"circle": "Another Circle"},
        {"position": 5},
        {"section": "unknown"},
    ):
        mount(page, html, {"privateContent": {**saved, **stale}})
        expect(menu).to_have_value("1")
        expect(page.locator(".event[aria-pressed=true] .number")).to_have_text("3")
        expect(page.get_by_role("button", name="Ana", exact=True, pressed=True)).to_be_visible()
        expect(page.get_by_role("button", name="Payments", pressed=True)).to_be_visible()


def test_new_focus_wins_even_when_saved_position_is_in_bounds(page: Page) -> None:
    paint = run(case_two_receipts_named_paint)

    def focused(step: int, subject: Member = jo) -> str:
        at = viewer.Focus(paint.attempts[step], member=subject)
        return viewer.render(viewer.Case(paint, at=at))

    mount(page, focused(0))
    page.locator(".event").first.click()
    saved = page.evaluate("saves.at(-1)")
    mount(page, focused(2), saved)
    expect(page.locator(".event[aria-pressed=true]")).to_contain_text("corrected Paint")
    mount(page, focused(1), saved)
    expect(page.locator("#circle")).to_have_value("1")
    expect(page.locator(".event[aria-pressed=true]")).to_contain_text("$50")
    mount(page, focused(0, maya), saved)
    expect(page.locator(".event[aria-pressed=true] .number")).to_have_text("1")
    expect(page.get_by_role("button", name="Maya", exact=True, pressed=True)).to_be_visible()


def test_large_member_ids_and_malformed_state_never_select_a_nearby_member(page: Page) -> None:
    a, b = member("Alex", id=2**53), member("Alex", id=2**53 + 1)
    c = member("Sam", id=2**60)

    @scenario(id="test.identity", start=circle("House", members=(a, b, c)))
    def story() -> Steps:
        """Sam records Alex's payment to the other Alex."""
        yield a.pays(b, cents(14), id="paid", on=SATURDAY).recorded_by(c, at=NOON)
        yield check(group.has_payment_count(1))

    html = viewer.render(run(story))
    mount(page, html)
    default = page.locator(".people [aria-pressed=true]").get_attribute("data-member")
    page.get_by_role("button", name=f"Alex (ID {a.id})", exact=True).click()
    page.locator(".event").first.click()
    saved = page.evaluate("saves.at(-1)")
    choice = saved["privateContent"]
    assert choice["member"] == {"id": str(a.id), "name": "Alex"}
    assert choice["group"] is None and choice["circle"] == "House"
    assert default == f"m{b.id}"
    mount(page, html, saved)
    expect(page.get_by_role("button", name=f"Alex (ID {a.id})", pressed=True)).to_be_visible()
    page.get_by_role("button", name="Sam").click()
    sam = page.evaluate("saves.at(-1)")
    assert sam["modelContent"]["member"] == {"id": str(c.id), "name": "Sam"}
    for patch in (
        {"group": "null"},
        {"circle": "Other"},
        {"story": "constructor"},
        {"member": {"id": a.id, "name": "Alex"}},
        {"member": {"id": str(a.id), "name": "Jo"}},
        {"member": {"id": "__proto__", "name": "Alex"}},
        {"section": "constructor"},
        {"section": ["payments"]},
        {"position": -1},
        {"position": 0.5},
        {"position": "0"},
    ):
        page.evaluate("state=>restore(state)", {"privateContent": {**choice, **patch}})
        expect(page.locator(".people [aria-pressed=true]")).to_have_attribute(
            "data-member", default
        )
        page.evaluate("state=>restore(state)", sam)
        expect(page.get_by_role("button", name="Sam", pressed=True)).to_be_visible()
    dirty = {
        **choice,
        "expanded": "yes",
        "inspector": "true",
        "rows": [-1, [], "0"],
        "disclosed": [-1, "1", 0, None, False, 2, {}, 1.5],
    }
    page.evaluate("state=>restore(state)", {"privateContent": dirty})
    expect(page.locator(".receipt:visible, details[open]")).to_have_count(0)
    assert page.evaluate("saves.length") == 1


def test_chapter_revision_includes_receipt_reference_even_with_the_same_illustration(
    page: Page,
) -> None:
    paint = run(case_two_receipts_named_paint)
    first, _, corrected = paint.attempts
    receipt = viewer.Receipt(paint, expense="paint", at=viewer.Focus(corrected, member=jo))
    chapter = viewer.Chapter(
        paint,
        title="Home",
        narration="Maya paid.",
        at=viewer.Focus(first, member=jo),
        visual=receipt,
    )
    second = replace(
        chapter, title="Correction", visual="members", at=viewer.Focus(corrected, member=maya)
    )
    story = viewer.Narrative(chapters=(chapter, second))
    html = viewer.render(paint, source="paint", narrative=story)
    mount(page, html)
    page.locator("#next").press("Enter")
    page.locator("#chapter-view summary").first.press("Enter")
    page.wait_for_function("saves.at(-1)?.privateContent.rows.length === 1")
    saved = page.evaluate("saves.at(-1)")
    mount(page, html, saved)
    expect(page.locator("#chapter-view details[open]")).to_have_count(1)
    expect(page.locator("#chapter-title")).to_have_text("Correction")
    for edited in (
        replace(chapter, visual=replace(receipt, at=viewer.Focus(corrected, member=maya))),
        replace(chapter, at=viewer.Focus(first, member=maya)),
        replace(chapter, label="Another label"),
        replace(chapter, narration="Updated."),
    ):
        changed = replace(story, chapters=(edited, second))
        mount(page, viewer.render(paint, source="paint", narrative=changed), saved)
        expect(page.locator("#chapter-title")).to_have_text("Home")
        expect(page.locator("#inspecting")).to_be_hidden()


def test_changed_amount_restarts_the_story_but_keeps_a_compatible_direct_cursor(page: Page) -> None:
    def fragment(amount: int, *, guided: bool) -> str:
        @scenario(id="test.new_amount", start=circle("Home", members=(maya, jo)))
        def story() -> Steps:
            """The same payment is recorded for a different amount in a later revision."""
            yield jo.pays(maya, cents(amount), id="first", on=SATURDAY).recorded_by(jo, at=NOON)
            yield check(group.has_payment_count(1))

        result = run(story)
        at = viewer.Focus(result.attempts[0], member=maya)
        first = viewer.Chapter(result, title="Payment", narration="Jo paid Maya.", at=at)
        second = replace(first, title="Account", visual="account")
        narrative = viewer.Narrative(chapters=(first, second)) if guided else None
        return viewer.render(result, source="payment", narrative=narrative)

    mount(page, fragment(100, guided=True))
    page.locator("#next").press("Enter")
    saved = page.evaluate("saves.at(-1)")
    assert saved["modelContent"]["event"] == "Jo paid Maya $1"
    mount(page, fragment(101, guided=True), saved)
    expect(page.locator("#chapter-title")).to_have_text("Payment")
    expect(page.locator("#chapter-event")).to_contain_text("$1.01")

    mount(page, fragment(100, guided=False))
    page.locator(".event").first.press("Enter")
    saved = page.evaluate("saves.at(-1)")
    mount(page, fragment(101, guided=False), saved)
    expect(page.locator(".event[aria-pressed=true]")).to_contain_text("Starting balances")
    expect(page.locator(".event").last).to_contain_text("$1.01")


def test_broken_chapter_link_is_not_an_inspection(page: Page) -> None:
    cases, story = settlement_story()
    mount(page, viewer.render(*cases, narrative=story))
    # Corrupt the link to a different, otherwise valid event in the same Circle.
    page.locator("#chapter-page template").first.evaluate("t => t.dataset.position='1'")
    page.locator("#inspect").press("Enter")
    expect(page.get_by_role("alert")).to_contain_text("no longer matches")
    expect(page.locator("#chapter-page")).to_be_hidden()
    expect(page.locator("#return")).to_be_hidden()
    expect(page.locator(".event[aria-pressed=true]")).to_contain_text("Bo paid Cy $10")
    assert page.evaluate("saves.at(-1).modelContent.chapter") is None


def test_oversized_or_rejected_saves_do_not_block_browsing(page: Page) -> None:
    result = payments(3)
    # The source occurs in both halves of the saved state. Count UTF-8 bytes.
    mount(page, viewer.render(result, source="é" * 4300))
    page.locator(".event").nth(1).click()
    expect(page.locator(".entries:visible details:visible")).to_have_count(1)
    assert page.evaluate("saves.length") == 0
    mount(page, viewer.render(result))
    page.evaluate("""() => {window.openai.setWidgetState = async value => {
       saves.push(value);
       throw new Error("Host rejected the save");
    }}""")
    for i in (1, 2, 0):
        page.locator(".event").nth(i).press("Enter")
        expect(page.locator(".entries:visible details:visible")).to_have_count(i)
    assert page.evaluate("saves.length") == 3
