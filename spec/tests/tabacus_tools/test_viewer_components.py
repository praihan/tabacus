"""Guard the viewer's rendering boundary and representative size limits."""

from dataclasses import replace
from html import unescape
from unittest.mock import patch

import pytest
from markupsafe import Markup

from casebook import (
    Steps,
    cents,
    circle,
    expect,
    group,
    named_split,
    payment,
    scenario,
    transfer,
)
from casebook.execution import run
from casebook.reporting import Names, failure_details
from scenarios.fixtures.maya_and_jo import jo, maya
from tabacus_tools import viewer
from tabacus_tools.viewer._changes import (
    changed_transfers,
    member_account,
    share_changes,
    suggested_senders,
)
from tabacus_tools.viewer._timeline import Timeline
from tabacus_tools.viewer.components.members import account_versions, member_row
from tabacus_tools.viewer.examples.expenses import expense_story
from tabacus_tools.viewer.examples.settlement import TITLE, settlement_story

from .viewer_samples import NOON, SATURDAY, fees, forgiven_payment, fragments, payments


def test_representative_walkthroughs_fit_the_host_limit() -> None:
    for name, fragment in fragments().items():
        assert len(fragment.encode()) <= 1_000_000, name


def test_render_is_deterministic_and_never_reruns_the_story() -> None:
    cases, story = settlement_story()
    with patch("tabacus_tools.replay.run", side_effect=AssertionError("reran the story")):
        fragment = viewer.render(*cases, title=TITLE, narrative=story)
        assert fragment == viewer.render(*cases, title=TITLE, narrative=story)
    text = unescape(fragment)
    for chapter in story.chapters:
        assert chapter.narration in text
        if chapter.caption:
            assert chapter.caption in text


def test_fragment_limit_counts_utf8_bytes() -> None:
    result = payments(79)
    extra = 1_000_000 - len(viewer.render(result, title="X").encode())
    title = "X" + "£" * (extra // 2) + "x" * (extra % 2)
    assert len(viewer.render(result, title=title).encode()) == 1_000_000
    with pytest.raises(ValueError, match="inline limit"):
        viewer.render(result, title=title + "x")


def test_text_and_navigation_labels_stay_inert_even_with_a_trust_marker() -> None:
    cases, story = settlement_story()
    hostile = Markup('</template><script>window.injected = true</script><b title="&">')
    page = replace(story.chapters[0], title=hostile, narration=hostile, label=hostile)
    case = replace(cases[0], label=hostile)
    fragment = viewer.render(
        case, cases[1], title=hostile, narrative=viewer.Narrative(chapters=(page,))
    )
    assert fragment.count("<script>") == 1 and fragment.count("</script>") == 1
    assert "&lt;/template&gt;&lt;script&gt;" in fragment
    assert str(hostile) not in fragment


def test_viewer_separates_forgiven_amounts_and_escapes_member_notes() -> None:
    note = Markup("<b>My treat</b>")
    result = forgiven_payment(note)
    debtor = member_account(result.final[None], jo)
    creditor = member_account(result.final[None], maya)
    assert (debtor.sent, debtor.debt_forgiven) == (400, 50)
    assert (creditor.received, creditor.credit_forgiven) == (400, 50)

    chapter = viewer.Chapter(result, title="Lunch", narration="Maya forgives the rest.")
    fragment = viewer.render(result, narrative=viewer.Narrative(chapters=(chapter,)))
    assert "Maya forgave Jo $0.50" in fragment
    assert "Forgiven by others" in fragment and "Forgiven for others" in fragment
    assert "Jo recorded both entries." in fragment
    assert "Payment note" in fragment and "&lt;b&gt;My treat&lt;/b&gt;" in fragment
    assert str(note) not in fragment


def test_new_shares_and_corrections_preserve_the_recorded_payment() -> None:
    stops = Timeline(viewer.Case(expense_story())).circles[None]
    electricity, correction = stops[2], stops[-1]
    assert list(share_changes(electricity)) == [
        ("electricity", None, cents(6000), [maya]),
        ("electricity", None, cents(3000), [jo]),
    ]
    assert list(share_changes(correction)) == [
        ("electricity", cents(6000), cents(4500), [maya]),
        ("electricity", cents(3000), cents(4500), [jo]),
        ("internet", cents(4000), cents(3000), [maya]),
        ("internet", cents(2000), cents(3000), [jo]),
    ]
    assert correction.before.payments == correction.state.payments
    before = member_account(correction.before, jo)
    after = member_account(correction.state, jo)
    assert before.sent == after.sent == 6500
    assert before.share == 6500 and after.share == 9000
    assert before.balance == cents(0) and after.balance == cents(-2500)


def test_removing_a_zero_share_changes_the_bill_even_when_the_account_is_identical() -> None:
    @scenario(id="test.zero", start=circle("Home", members=(maya, jo)))
    def story() -> Steps:
        """A recorded zero share disappears when the split changes."""
        split = named_split("rent")
        terms = split.definition("january")
        yield terms.starts_on(SATURDAY, weights={maya: 2, jo: 1}).recorded_by(maya, at=NOON)
        yield maya.pays_for("bill", cents(1), on=SATURDAY, split=split).recorded_by(maya, at=NOON)
        yield terms.correct_to({maya: 1}).recorded_by(maya, at=NOON)
        yield expect(group.everyone_is_settled())

    result = run(story)
    assert result.passed
    charge, stop = Timeline(viewer.Case(result)).circles[None][-2:]
    assert ("bill", None, cents(0), [jo]) in share_changes(charge)
    assert stop.before.expenses["bill"].shares[jo] == cents(0)
    assert jo not in stop.state.expenses["bill"].shares
    assert member_account(stop.before, jo) == member_account(stop.state, jo)
    assert list(share_changes(stop)) == [("bill", cents(0), None, [jo])]


def test_account_versions_include_totals_even_when_the_member_stays_settled() -> None:
    @scenario(id="test.personal", start=circle("Home", members=(maya, jo)))
    def story() -> Steps:
        """Each member covers a personal expense."""
        for who in (maya, jo):
            yield who.pays_for(who.name, cents(500), on=SATURDAY, split={who: 1}).recorded_by(
                who, at=NOON
            )
        yield expect(group.everyone_is_settled())

    result = run(story)
    assert result.passed
    stops = Timeline(viewer.Case(result)).circles[None]
    before, after = [account for account, _ in account_versions(stops, maya)]
    assert before.balance == after.balance == cents(0)
    assert before.suggestions == after.suggestions == ()
    assert before.paid == before.share == 0
    assert after.paid == after.share == 500


def test_distinguish_plan_order_amounts_and_recipients() -> None:
    base = fees(6).initial[None]
    a, b, c, *_ = base.balances
    old = replace(base, suggestions=(transfer(a, b, cents(1)), transfer(a, c, cents(9999))))
    swapped = (transfer(a, b, cents(9999)), transfer(a, c, cents(1)))
    reordered = replace(old, suggestions=old.suggestions[::-1])
    # A reordered plan changes the displayed lines without switching counterparties.
    assert not changed_transfers(old.suggestions, reordered.suggestions)
    assert member_account(old, a) != member_account(reordered, a)
    sender = str(member_row([(member_account(old, a), {})], Names(old)))
    recipient = str(member_row([(member_account(old, c), {})], Names(old)))
    assert sender.index("Pay B $0.01") < sender.index("Pay C $99.99")
    assert "Collect $99.99 from A" in recipient
    assert changed_transfers(old.suggestions, old.suggestions[1:]) == {old.suggestions[0]}
    assert changed_transfers(old.suggestions, swapped) == {*old.suggestions, *swapped}
    reversed_payment = transfer(b, a, cents(1))
    assert changed_transfers(old.suggestions[:1], (reversed_payment,)) == {
        old.suggestions[0],
        reversed_payment,
    }
    assert changed_transfers((), old.suggestions) == set(old.suggestions)
    assert changed_transfers(old.suggestions, ()) == set(old.suggestions)


def test_plan_comparisons_preserve_member_and_sender_order() -> None:
    base = fees(6).initial[None]
    a, b, c, d, e, *_ = base.balances
    before = (transfer(b, e, cents(3)), transfer(b, d, cents(1)), transfer(a, d, cents(2)))
    after = (transfer(c, d, cents(2)), transfer(b, d, cents(1)))
    state = replace(base, suggestions=before)

    assert state.suggestions_for(b) == before[:2]
    assert state.suggestions_for(d) == before[1:]
    assert state.suggestions_for(c) == ()
    # Keep A's old row, append C and show B only once across both plans.
    assert suggested_senders(before, after) == (b, a, c)
    assert suggested_senders((), ()) == ()


def test_account_tracks_a_new_recipient_even_when_the_balance_stays_put() -> None:
    (half, part), _ = settlement_story()
    focus = Timeline(half).resolve()
    before = member_account(focus.stop.before, focus.member)
    after = member_account(focus.stop.state, focus.member)
    assert before.balance == after.balance == cents(-1000)
    assert before.suggestions[0].recipient.name == "Dev"
    assert after.suggestions[0].recipient.name == "Cy"

    # Paying $9 instead of $10 leaves Ana's entire account unchanged.
    control = Timeline(part).resolve()
    assert member_account(control.stop.state, control.member) == before


def test_only_the_failed_expectation_is_rendered_with_its_payment_filters() -> None:
    deposit, part = payment("deposit"), payment("part")

    @scenario(id="test.filters", start=circle("Home", members=(maya, jo)))
    def story() -> Steps:
        """Only the second payment counts towards the disputed total."""
        yield jo.pays(maya, cents(100), id=deposit.id, on=SATURDAY).recorded_by(jo, at=NOON)
        yield jo.pays(maya, cents(6101), id=part.id, on=SATURDAY).recorded_by(maya, at=NOON)
        yield expect(
            group.has_payment_count(2),
            group.has_payment_count(1, sender=jo, recipient=maya, after=deposit),
            part.was_recorded_by(maya),
            part.was_recorded_by(maya, at=NOON),
            group.has_payment_total(cents(12000), sender=jo, recipient=maya, after=deposit),
        )

    result = run(story)
    assert failure_details(result.steps[-1]) == (
        "Gross payment total from Jo to Maya after 'deposit'",
        "$120.00",
        "$61.01",
    )
    with pytest.raises(ValueError, match="failed step"):
        failure_details(result.steps[-2])
    fragment = unescape(viewer.render(result))
    assert "Gross payment total from Jo to Maya after 'deposit'" in fragment
    assert "Payment count" not in fragment
    assert fragment.count('role="alert"') == 1
