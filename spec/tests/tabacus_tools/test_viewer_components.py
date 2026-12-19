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
    expense,
    group,
    member,
    named_split,
    payment,
    scenario,
    transfer,
)
from casebook.execution import run
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.groups.test_opposite_debts import case_two_receipts_named_paint
from tabacus_tools import viewer
from tabacus_tools.viewer._changes import changed_transfers, member_account, share_changes
from tabacus_tools.viewer._formatting import Names
from tabacus_tools.viewer._timeline import Timeline
from tabacus_tools.viewer.components.checks import check_text
from tabacus_tools.viewer.components.common import instructions
from tabacus_tools.viewer.components.members import account_versions
from tabacus_tools.viewer.components.receipts import _same_payers
from tabacus_tools.viewer.components.summary import _evidence
from tabacus_tools.viewer.examples.expenses import expense_story
from tabacus_tools.viewer.examples.settlement import TITLE, settlement_story

from .helpers import unpaid_rent
from .viewer_samples import NOON, SATURDAY, bills, fees, fragments, payments


def test_representative_walkthroughs_fit_the_host_limit() -> None:
    for name, fragment in fragments().items():
        assert len(fragment.encode()) <= 1_000_000, name


def test_reuses_recorded_evidence_and_emits_no_snapshot_payload() -> None:
    cases, story = settlement_story()
    with patch("tabacus_tools.replay.run", side_effect=AssertionError("reran the story")):
        fragment = viewer.render(*cases, title=TITLE, narrative=story)
        assert fragment == viewer.render(*cases, title=TITLE, narrative=story)
    assert type(fragment) is str
    assert '<template id="evidence">' not in fragment
    assert "mountViewer" not in fragment
    assert fragment.count('data-from="3" data-members="m2 m3"') == 2  # One payment per case.
    assert fragment.count("<strong>Bo paid Cy</strong>") == 2


def test_inspect_reuses_the_direct_replay_and_chapter_text() -> None:
    cases, story = settlement_story()
    direct = viewer.render(*cases, title=TITLE)
    guided = viewer.render(*cases, title=TITLE, narrative=story)
    shell = direct[direct.index('<div class="shell"') : direct.index("<script>")]
    assert guided.count(shell) == 1
    text = unescape(guided)
    for chapter in story.chapters:
        assert text.count(chapter.narration) == 1
        if chapter.caption:
            assert text.count(chapter.caption) == 1


def test_unchanged_expenses_need_only_one_row_each() -> None:
    result = bills(78)
    fragment = viewer.render(result, title="Bills")
    assert fragment.count("data-from=") == len(result.attempts)
    assert "data-until=" not in fragment


def test_chapter_source_is_optional_and_does_not_version_the_content() -> None:
    cases, story = settlement_story()
    plain = viewer.render(*cases, narrative=story)
    labeled = viewer.render(*cases, source="review", narrative=story)
    assert 'data-source="review"' in labeled
    assert 'data-source="' not in plain
    assert labeled.replace(' data-source="review"', "") == plain


def test_longer_payment_run_and_exact_byte_limit() -> None:
    result = payments(79)
    fragment = viewer.render(result, title="X")
    assert "chapter-sheet" not in fragment
    assert fragment.count("<details data-from=") == 79
    # Fill the available space with a multibyte title.
    extra = 1_000_000 - len(fragment.encode())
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
    assert 'data-before="$0" data-now="—"' in str(_evidence(stop))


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
    (before, first), (after, rest) = account_versions(stops, maya)
    assert before.balance == after.balance == cents(0)
    assert before.suggestions == after.suggestions == ()
    assert before.paid == before.share == 0
    assert after.paid == after.share == 500
    assert first == {"data-at": 0}
    assert rest == {"data-from": 1, "data-until": None}


def test_distinguish_plan_order_amounts_and_recipients() -> None:
    base = fees(6).initial[None]
    a, b, c, *_ = base.balances
    old = replace(base, suggestions=(transfer(a, b, cents(1)), transfer(a, c, cents(9999))))
    swapped = (transfer(a, b, cents(9999)), transfer(a, c, cents(1)))
    reordered = replace(old, suggestions=old.suggestions[::-1])
    # A reordered plan changes the displayed lines without switching counterparties.
    assert not changed_transfers(old.suggestions, reordered.suggestions)
    assert member_account(old, a) != member_account(reordered, a)
    assert instructions(member_account(old, a), Names(old)) == ["Pay B $0.01", "Pay C $99.99"]
    assert instructions(member_account(old, c), Names(old)) == ["Collect $99.99 from A"]
    assert changed_transfers(old.suggestions, old.suggestions[1:]) == {old.suggestions[0]}
    assert changed_transfers(old.suggestions, swapped) == {*old.suggestions, *swapped}
    reversed_payment = transfer(b, a, cents(1))
    assert changed_transfers(old.suggestions[:1], (reversed_payment,)) == {
        old.suggestions[0],
        reversed_payment,
    }
    assert changed_transfers((), old.suggestions) == set(old.suggestions)
    assert changed_transfers(old.suggestions, ()) == set(old.suggestions)


def test_evidence_marks_balance_and_suggestion_changes_independently() -> None:
    (half, part), _ = settlement_story()
    switched = str(_evidence(Timeline(half).resolve().stop))
    paid = str(_evidence(Timeline(part).resolve().stop))
    # Both debtors switch recipients at $10. Only Bo's suggestion changes at $9.
    assert 'data-changed-senders="m1 m2"' in switched and 'data-changed-senders="m2"' in paid
    assert 'data-changed-plans="m4 m3 m2 m1"' in switched and 'data-changed-plans="m3 m2"' in paid
    for proof in (switched, paid):
        assert 'data-changed-balances="m3 m2"' in proof
        assert 'data-senders="m1 m2"' in proof


def test_receipt_compares_payer_identity_and_shared_contributions_without_order() -> None:
    bill = expense_story().final[None].expenses["electricity"]
    # A different run can reuse an ID with another name or a name with another ID.
    for other in (member("Maya", id=99), member("Other", id=maya.id)):
        assert not _same_payers(bill, replace(bill, paid_by=frozendict({other: bill.charge})))
    shared = replace(bill, paid_by=frozendict({maya: cents(1000), jo: cents(8000)}))
    reordered = replace(bill, paid_by=frozendict({jo: cents(8000), maya: cents(1000)}))
    changed = replace(bill, paid_by=frozendict({maya: cents(1001), jo: cents(7999)}))
    assert _same_payers(shared, reordered)
    assert not _same_payers(shared, changed)


def test_summary_distinguishes_redistributed_amounts_from_a_smaller_debt() -> None:
    ana, dev, flo = member("Ana", id=1), member("Dev", id=2), member("Flo", id=3)
    tickets = expense("tickets")

    @scenario(id="test.requests", start=circle("Club", members=(ana, dev, flo)))
    def story() -> Steps:
        """Dev and Flo swap contributions, Ana pays $10, then covers a $10 price increase."""
        yield tickets.charge(
            cents(10000), on=SATURDAY, split={ana: 1}, paid_by={dev: cents(9999), flo: cents(1)}
        ).recorded_by(dev, at=NOON)
        yield tickets.correct_charge(
            cents(10000), paid_by={dev: cents(1), flo: cents(9999)}
        ).recorded_by(flo, at=NOON)
        yield ana.pays(flo, cents(1000), id="first", on=SATURDAY).recorded_by(ana, at=NOON)
        yield tickets.correct_charge(
            cents(11000), paid_by={ana: cents(1000), dev: cents(2000), flo: cents(8000)}
        ).recorded_by(flo, at=NOON)
        yield expect(ana.owes(cents(9000)))

    result = run(story)
    assert result.passed
    stops = Timeline(viewer.Case(result)).circles[None]
    swap, payment, correction = stops[2:]
    for stop in (swap, payment, correction):
        assert 'data-changed-senders="m1"' in str(_evidence(stop))
    assert swap.before.balances[ana] == swap.state.balances[ana] == cents(-10000)
    assert payment.state.balances[ana] == correction.state.balances[ana] == cents(-9000)
    assert not list(share_changes(swap)) and not list(share_changes(payment))
    assert list(share_changes(correction)) == [("tickets", cents(10000), cents(11000), [ana])]
    assert member_account(correction.state, ana).sent == 1000


def test_direct_note_belongs_only_to_the_exact_focus_in_its_circle() -> None:
    paint = run(case_two_receipts_named_paint)
    case = viewer.Case(paint, at=viewer.Focus(paint.attempts[0], member=maya), note="Only at Home.")
    fragment = viewer.render(case, run(case_two_receipts_named_paint))
    assert fragment.count("Only at Home.") == 1
    assert fragment.count("About Maya · AI note") == 1
    assert (
        fragment.index('data-group="home"')
        < fragment.index("Only at Home.")
        < fragment.index('data-group="studio"')
    )


def test_inspector_preserves_payment_filters_recorders_and_failed_total() -> None:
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
    stop = Timeline(viewer.Case(result)).circles[None][-1]
    name = Names(stop.state)
    assert [check_text(check, name) for check in stop.checks] == [
        ["Payment count · 2"],
        ["Payment count from Jo to Maya after “deposit” · 1"],
        ["Part recorded by · Maya"],
        ["Part recorded by · Maya on Nov 7, 2026 · 12:00 UTC"],
        [
            "Gross payment total from Jo to Maya after “deposit”",
            "Expected · $120",
            "Observed · $61.01",
        ],
    ]


def test_inspector_distinguishes_missing_payments_from_a_zero_amount() -> None:
    @scenario(id="test.missing", start=circle("Home", members=(jo, maya)))
    def story() -> Steps:
        """No payment was recorded."""
        yield expect(payment("deposit").has_amount(cents(0)))

    result = run(story)
    assert check_text(result.steps[-1], Names(result.final[None])) == [
        "Deposit amount",
        "Expected · $0",
        "Observed · No record for deposit",
    ]


def test_inspector_keeps_history_order_and_identifies_invalid_expected_edits() -> None:
    @scenario(id="test.history", start=circle("Home", members=(jo, maya)))
    def story() -> Steps:
        """Two payments at noon followed by an incorrect history expectation."""
        first = jo.pays(maya, cents(1), id="1", on=SATURDAY).recorded_by(jo, at=NOON)
        second = jo.pays(maya, cents(2), id="2", on=SATURDAY).recorded_by(maya, at=NOON)
        invalid = jo.pays(jo, cents(3), id="3", on=SATURDAY).recorded_by(jo, at=NOON)
        yield first
        yield second
        yield expect(group.has_history(second, first, invalid))

    result = run(story)
    assert not result.passed
    label, expected, observed = check_text(result.steps[-1], Names(result.final[None]))
    assert label == "Accepted history"
    assert expected.startswith("Expected · 1. Payment 2") and "2. Payment 1" in expected
    assert "Invalid edit · A payment needs two distinct members." in expected
    assert observed.startswith("Observed · 1. Payment 1") and "2. Payment 2" in observed
    assert "Recorded by Maya on Nov 7, 2026 · 12:00 UTC" in observed
    assert "Payment 3" not in observed


def test_inspector_distinguishes_an_existing_one_off_split_from_a_missing_bill() -> None:
    @scenario(id="test.split", start=circle("Home", members=(jo, maya)))
    def story() -> Steps:
        """An existing bill lacks the expected named split."""
        yield maya.pays_for("paint", cents(200), on=SATURDAY, split={jo: 1}).recorded_by(
            maya, at=NOON
        )
        yield expect(expense("paint").uses_definition(named_split("repairs").definition("winter")))

    result = run(story)
    assert not result.passed
    assert check_text(result.steps[-1], Names(result.final[None])) == [
        "Paint split",
        "Expected · Repairs · winter",
        "Observed · One-off split",
    ]


def test_accepts_all_circles_and_suppresses_guidance_on_failure() -> None:
    paint = run(case_two_receipts_named_paint)
    at = viewer.Focus(paint.attempts[-1], member=jo)
    chapter = viewer.Chapter(paint, at=at, title="Paint", narration="Two Circles", visual="account")
    story = viewer.Narrative(chapters=(chapter,))
    fragment = viewer.render(paint, narrative=story)
    assert "Home · home" in fragment and "Studio · studio" in fragment
    assert "chapter-sheet" in fragment
    failed = viewer.render(run(unpaid_rent), paint, narrative=story)
    assert "Replay stopped" in failed and "chapter-sheet" not in failed
    with pytest.raises(ValueError, match="in this walkthrough"):
        viewer.render(run(case_two_receipts_named_paint), narrative=story)
