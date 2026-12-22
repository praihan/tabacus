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
    day,
    exact_shares,
    expect,
    expense,
    group,
    named_split,
    payment,
    scenario,
    suggested_payment,
)
from casebook.execution import run
from casebook.reporting import Names, failure_details, render_trace
from scenarios.fixtures.maya_and_jo import jo, maya
from tabacus_tools import viewer
from tabacus_tools.viewer._changes import (
    changed_suggestions,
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
    result = payments(1)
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


def test_signed_contributions_in_accounts_receipts_and_rejected_edits() -> None:
    @scenario(id="test.signed_contributions", start=circle("Home", members=(maya, jo)))
    def story() -> Steps:
        """The amounts on the expense differ from those in the rejected edit."""
        bill = expense("paint")
        yield bill.costs(
            cents(0),
            on=SATURDAY,
            contributions={maya: cents(-250), jo: cents(250)},
            split={maya: 1, jo: 1},
        ).recorded_by(maya, at=NOON)
        yield (
            bill.correct(final_cost=cents(0), contributions={maya: cents(-300), jo: cents(250)})
            .recorded_by(jo, at=NOON)
            .expect_rejection(because="Contributions total -50 cents. The final cost is 0 cents.")
        )

    result = run(story)
    assert result.passed
    account = member_account(result.final[None], maya)
    assert account.contributions == -250
    assert account.received == account.sent == 0
    fragment = viewer.render(result)
    assert "Contribution" in fragment and "-$2.50" in fragment
    assert "Maya recorded Paint for $0" in fragment
    assert "Proposed contributions" in fragment and "Maya -$3, Jo $2.50" in fragment
    assert "Paid by Maya" not in fragment
    assert "Maya -$2.50" in render_trace(result)


def test_replay_distinguishes_proposed_and_saved_expense_dates() -> None:
    bill = expense("parking")
    parking = named_split("parking")
    friday = day("2026-11-06")
    thursday = day("2026-11-05")

    @scenario(id="test.expense_dates", start=circle("Home", members=(maya, jo)))
    def story() -> Steps:
        """Maya can move parking back to Friday, the agreement's first day."""
        terms = parking.definition("weekend")
        yield terms.starts_on(friday, weights={jo: 1}).recorded_by(jo, at=NOON)
        yield maya.pays_for(bill.id, cents(500), on=SATURDAY, split=parking).recorded_by(
            maya, at=NOON
        )
        yield (
            bill.correct(on=thursday)
            .recorded_by(maya, at=NOON)
            .expect_rejection(
                because="Expense 'parking' uses split 'parking', which has no definition on or before 2026-11-05."
            )
        )
        yield bill.correct(on=friday).recorded_by(maya, at=NOON)

    result = run(story)
    assert result.passed
    fragment = viewer.render(result)
    assert "Maya tried to move Parking to Nov 5, 2026" in fragment
    assert "Proposed date" in fragment and "Previous date" in fragment
    assert "Maya moved Parking from Nov 7, 2026 to Nov 6, 2026" in fragment
    assert "Paid by Maya · Nov 6, 2026" in fragment
    assert "Paid by Maya · Nov 5, 2026" not in fragment


def test_exact_shares_in_receipts_and_rejected_corrections() -> None:
    @scenario(id="test.exact_amounts", start=circle("Home", members=(maya, jo)))
    def story() -> Steps:
        """A rejected split remains visible on its receipt alone."""
        bill = expense("paint")
        fixed = exact_shares({maya: cents(450), jo: cents(0)})
        yield maya.pays_for(bill.id, cents(450), on=SATURDAY, split=fixed).recorded_by(
            maya, at=NOON
        )
        yield (
            bill.correct(final_cost=cents(500), split=exact_shares({maya: cents(499)}))
            .recorded_by(jo, at=NOON)
            .expect_rejection(because="Exact shares total 499 cents. The final cost is 500 cents.")
        )
        yield bill.correct(final_cost=cents(500), split=exact_shares({jo: cents(500)})).recorded_by(
            jo, at=NOON
        )

    result = run(story)
    assert result.passed
    fragment = viewer.render(result)
    assert "One-off · By exact amount" in fragment
    assert "By exact amount · Maya $4.50, Jo $0" in fragment
    assert "Proposed split" in fragment and "By exact amount · Maya $4.99" in fragment
    assert "By exact amount · Jo $5" in fragment
    assert "Weights" not in fragment
    trace = render_trace(result)
    assert "by exact amount (Maya $4.50, Jo $0.00)" in trace
    assert "by exact amount (Maya $4.99)" in trace
    assert "by exact amount (Jo $5.00)" in trace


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
        yield terms.correct(weights={maya: 1}).recorded_by(maya, at=NOON)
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
    assert before.contributions == before.share == 0
    assert after.contributions == after.share == 500


def test_distinguish_plan_order_amounts_and_recipients() -> None:
    base = fees(6).initial[None]
    a, b, c, *_ = base.balances
    old = replace(
        base, suggestions=(suggested_payment(a, b, cents(1)), suggested_payment(a, c, cents(9999)))
    )
    swapped = (suggested_payment(a, b, cents(9999)), suggested_payment(a, c, cents(1)))
    reordered = replace(old, suggestions=old.suggestions[::-1])
    # A reordered plan changes the displayed lines without switching counterparties.
    assert not changed_suggestions(old.suggestions, reordered.suggestions)
    assert member_account(old, a) != member_account(reordered, a)
    sender = str(member_row([(member_account(old, a), {})], Names(old)))
    recipient = str(member_row([(member_account(old, c), {})], Names(old)))
    assert sender.index("Pay B $0.01") < sender.index("Pay C $99.99")
    assert "Collect $99.99 from A" in recipient
    assert changed_suggestions(old.suggestions, old.suggestions[1:]) == {old.suggestions[0]}
    assert changed_suggestions(old.suggestions, swapped) == {*old.suggestions, *swapped}
    reversed_payment = suggested_payment(b, a, cents(1))
    assert changed_suggestions(old.suggestions[:1], (reversed_payment,)) == {
        old.suggestions[0],
        reversed_payment,
    }
    assert changed_suggestions((), old.suggestions) == set(old.suggestions)
    assert changed_suggestions(old.suggestions, ()) == set(old.suggestions)


def test_plan_comparisons_preserve_member_and_sender_order() -> None:
    base = fees(6).initial[None]
    a, b, c, d, e, *_ = base.balances
    before = (
        suggested_payment(b, e, cents(3)),
        suggested_payment(b, d, cents(1)),
        suggested_payment(a, d, cents(2)),
    )
    after = (suggested_payment(c, d, cents(2)), suggested_payment(b, d, cents(1)))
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
            group.has_payment_count(1, sender=jo, recipient=maya, recorded_after=deposit),
            part.was_recorded_by(maya),
            part.was_recorded_by(maya, at=NOON),
            group.has_payment_total(
                cents(12000), sender=jo, recipient=maya, recorded_after=deposit
            ),
        )

    result = run(story)
    assert failure_details(result.steps[-1]) == (
        "Gross payment total from Jo to Maya recorded after 'deposit'",
        "$120.00",
        "$61.01",
    )
    with pytest.raises(ValueError, match="failed step"):
        failure_details(result.steps[-2])
    fragment = unescape(viewer.render(result))
    assert "Gross payment total from Jo to Maya recorded after 'deposit'" in fragment
    assert "Payment count" not in fragment
    assert fragment.count('role="alert"') == 1
