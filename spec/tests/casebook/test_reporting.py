"""Reporting renders the observations and snapshots captured in a RunResult."""

from typing import TYPE_CHECKING

import pytest

from casebook import (
    GroupedSteps,
    Steps,
    cents,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    expense,
    group,
    in_group,
    instant,
    member,
    named_split,
    payment,
    scenario,
)
from casebook.declaration.expectations import BalanceEquals
from casebook.execution import run
from casebook.reporting import failure_details, render_failure, render_summary, render_trace
from casebook.results import (
    AttemptResult,
    CheckResult,
    Groups,
    Location,
    Rejected,
    RunResult,
    Snapshot,
)

from .home_and_studio import home_utilities_due, home_utilities_settled, jo, pay_utilities


def test_summary_shows_the_focused_members_suggestions_before_later_settlement() -> None:
    ana, bo = member("Ana", id=1), member("Bo", id=2)
    first, second = member("Alex", id=3), member("Alex", id=4)
    on, at = day("2026-11-07"), instant("2026-11-07 12:00Z")

    @scenario(id="test.change", start=circle("Club", members=(ana, bo, first, second)))
    def story() -> Steps:
        """Bo's partial payment changes which Alex Ana should pay."""
        yield second.pays_for("coffee", dollars(10), on=on, split={ana: 1}).recorded_by(ana, at=at)
        yield first.pays_for("lunch", dollars(20), on=on, split={bo: 1}).recorded_by(bo, at=at)
        yield bo.pays(first, dollars(10), on=on, id="half").recorded_by(bo, at=at).focus_on(ana)
        yield ana.pays(first, dollars(10), on=on, id="coffee").recorded_by(ana, at=at)
        yield bo.pays(second, dollars(10), on=on, id="rest").recorded_by(bo, at=at)

    summary = render_summary(run(story))
    assert "test.change · Passed" in summary
    assert "Focus [Club] step 3 · half: Bo to Alex (ID 3), $10.00" in summary
    assert "Before · Ana owes $10.00 · Suggested payments: Ana to Alex (ID 4) $10.00" in summary
    assert "After · Ana owes $10.00 · Suggested payments: Ana to Alex (ID 3) $10.00" in summary
    assert "Bo to Alex (ID 4)" not in summary
    assert "Final Club · 3 recorded payments totaling $30.00 · Everyone is settled." in summary


def test_reports_keep_fixture_payments_and_rejections_in_their_own_circles() -> None:
    @scenario(id="test.local", start={"paid": home_utilities_settled, "due": home_utilities_due})
    def story() -> GroupedSteps:
        """Retrying a payment leaves the other Circle's debt open."""
        retry = pay_utilities.expect_rejection(because="Duplicate payment ID in this circle.")
        yield in_group("paid")(retry.focus_on(jo))
        yield in_group("due")(expect(jo.owes(dollars(40))))

    result = run(story)
    summary = render_summary(result)
    assert "Focus [paid] step 1" in summary and "rejected as expected" in summary
    assert summary.count("Jo is settled · Suggested payments: (none)") == 2
    assert (
        "Final Home [paid] · 1 recorded payment totaling $40.00 · Everyone is settled." in summary
    )
    assert (
        "Final Home [due] · 0 recorded payments totaling $0.00 · Maya can collect $40.00" in summary
    )

    trace = render_trace(result).splitlines()
    assert len(trace) == len(result.steps) + 1
    assert "[paid] fixture home.utilities_settled, step 1" in trace[3]
    assert "[paid] step 1" in trace[-2] and "rejected as expected" in trace[-2]
    assert trace[-1] == "✓ [due] step 2 · Jo owes $40.00"
    with pytest.raises(ValueError, match="requires a failed run"):
        render_failure(result)


def test_render_a_result_without_running_a_story() -> None:
    jo = member("Jo", id=1)
    maya = member("Maya", id=2)
    empty = frozendict()
    state = Snapshot("Home", frozendict({jo: cents(-1), maya: cents(1)}), (), empty, empty, (), ())
    groups: Groups = frozendict({None: state})
    location = Location("test.trace", "scenario", 1, None)
    check = BalanceEquals(jo, cents(0))
    if TYPE_CHECKING:
        # Both values must be money even when they agree with each other.
        CheckResult(location, (check, 0, 0), state)  # ty: ignore[invalid-argument-type]
        CheckResult(location, (check, cents(0), 0), state)  # ty: ignore[invalid-argument-type]
    step = CheckResult(location, (check, cents(0), cents(-1)), state)
    result = RunResult("test.trace", "Jo has a balance.", groups, (step,))
    summary = render_summary(result)
    assert "test.trace · Failed at [Home] step 1" in summary
    assert "No marked attempt reached." in summary
    assert "Jo owes $0.01, Maya can collect $0.01" in summary
    trace = render_trace(result)
    assert trace == render_failure(result)
    assert "[Home] step 1" in trace
    assert "observed 'Jo owes $0.01'" in trace


def test_trace_counts_edits_to_one_ledger_entry() -> None:
    lunch = expense("lunch")
    at = instant("2026-09-01 12:00Z")
    bill = jo.pays_for(lunch.id, dollars(5), on=day("2026-09-01"), split={jo: 1})
    original = bill.recorded_by(jo, at=at)
    correction = lunch.correct(dollars(6)).recorded_by(jo, at=at)

    @scenario(id="test.changes", start=circle("Home", members=(jo,)))
    def story() -> Steps:
        """One lunch and its correction make two edits."""
        yield expect(group.has_empty_history(), group.suggests_no_payments())
        yield original
        yield expect(group.has_history(original))
        yield correction
        yield expect(group.has_history(original, correction))

    result = run(story)
    assert result.passed, render_failure(result)
    trace = render_trace(result)
    assert "The edit history is empty." in trace
    assert "No payments suggested." in trace
    assert "Edit history matches (1 edit)." in trace
    assert "Edit history matches (2 edits)." in trace


@pytest.mark.parametrize(("key", "observed"), [("lunch", "2026-09-02"), ("tea", "missing 'tea'")])
def test_expense_date_check_reports_the_current_date_or_missing_entry(
    key: str, observed: str
) -> None:
    lunch = expense("lunch")
    original, revised = day("2026-09-01"), day("2026-09-02")
    at = instant("2026-09-03 12:00Z")

    @scenario(id="test.expense_date", start=circle("Home", members=(jo,)))
    def story() -> Steps:
        """A date check uses the saved expense date even when both entries were recorded later."""
        yield jo.pays_for(lunch.id, dollars(5), on=original, split={jo: 1}).recorded_by(jo, at=at)
        yield lunch.correct(on=revised).recorded_by(jo, at=at)
        yield expect(lunch.is_dated(revised), expense(key).is_dated(original))

    result = run(story)
    assert not result.passed
    assert failure_details(result.steps[-1]) == (f"{key} expense date", "2026-09-01", observed)
    trace = render_trace(result)
    assert "lunch: correct expense, date 2026-09-02" in trace
    assert "lunch expense date: 2026-09-02" in trace


def test_unrecordable_payment_shows_expected_edit_and_empty_history() -> None:
    jo, maya = member("Jo", id=1), member("Maya", id=2)
    payment = jo.pays(maya, cents(0), on=day("2026-09-01"), id="lunch").recorded_by(
        jo, at=instant("2026-09-01 09:00Z")
    )

    @scenario(id="test.zero_payment_history", start=circle("Home", members=(jo, maya)))
    def story() -> Steps:
        """Look for a zero-cent payment in an empty history."""
        yield expect(group.has_history(payment))

    result = run(story)
    assert not result.passed
    assert result.initial == result.final
    trace = render_failure(result)
    assert "expected lunch: Jo to Maya, $0.00" in trace
    assert "invalid edit: A payment amount must be a positive number of whole cents." in trace
    assert "found (none)" in trace


def test_expected_boolean_weight_cannot_match_a_recorded_weight_of_one() -> None:
    jo = member("Jo", id=1)
    terms = named_split("rent").definition("september")
    on, at = day("2026-09-01"), instant("2026-09-01 09:00Z")
    recorded = terms.starts_on(on, weights={jo: 1}).recorded_by(jo, at=at)
    expected = terms.starts_on(on, weights={jo: True}).recorded_by(jo, at=at)

    @scenario(id="test.boolean_weight_history", start=circle("Home", members=(jo,)))
    def story() -> Steps:
        """Compare a recorded weight of one with an expected boolean weight."""
        yield recorded
        yield expect(group.has_history(expected))

    result = run(story)
    accepted, mismatch = result.steps
    assert accepted.passed and not mismatch.passed
    assert mismatch.before.history == mismatch.after.history == (recorded,)
    trace = render_failure(result)
    assert "invalid edit: A share weight must be a positive whole number." in trace
    assert "found rent: define september" in trace


def test_failed_trace_and_snapshots_come_from_the_same_run() -> None:
    jo, maya = member("Jo", id=1), member("Maya", id=2)
    parking = expense("parking")

    @scenario(id="test.parking_trace", start=circle("Garage", members=(jo, maya)))
    def story() -> Steps:
        """A failed balance check shows the member's share and contribution.

        Maya paid $20 toward her $45 share.
        """
        yield parking.costs(
            dollars(80),
            on=day("2026-09-12"),
            contributions={jo: dollars(60), maya: dollars(20)},
            split=equal_weights(jo, maya),
        ).recorded_by(jo, at=instant("2026-09-12 18:00Z"))
        yield (
            parking.correct(dollars(90))
            .recorded_by(maya, at=instant("2026-09-13 10:00Z"))
            .expect_rejection(
                because="Contributions total 8000 cents. The final cost is 9000 cents."
            )
        )
        yield parking.correct(
            final_cost=dollars(90), contributions={jo: dollars(70), maya: dollars(20)}
        ).recorded_by(maya, at=instant("2026-09-13 10:05Z"))
        yield expect(maya.owes(dollars(45)))
        pytest.fail("The runner resumed after the wrong balance.")

    result = run(story)
    _, refusal, correction, failure = result.steps
    assert isinstance(refusal, AttemptResult)
    assert refusal.passed and isinstance(refusal.observation, Rejected)
    assert refusal.before == refusal.after
    assert refusal.after.expenses[parking.id].cost == dollars(80)
    assert correction.passed and not failure.passed
    assert correction.after == failure.before == failure.after == result.final[None]
    bill = result.final[None].expenses[parking.id]
    assert bill.shares[maya] == dollars(45)
    assert bill.contributions[maya] == dollars(20)

    text = render_failure(result)
    heading = text.splitlines()[0]
    assert story.id in heading
    assert story.title in heading
    assert result.description and result.description not in text
    assert "on 2026-09-12" in text and "recorder Jo, 2026-09-12T18:00:00Z" in text
    assert "rejected as expected" in text and "correct expense, final cost $90.00" in text
    assert "Expected 'Maya owes $45.00', observed 'Maya owes $25.00'." in text
    assert "parking: Maya's share $45.00, contribution $20.00." in text


def test_failure_distinguishes_missing_payments_from_a_zero_amount() -> None:
    jo, maya = member("Jo", id=1), member("Maya", id=2)

    @scenario(id="test.missing", start=circle("Home", members=(jo, maya)))
    def story() -> Steps:
        """No payment was recorded."""
        yield expect(payment("deposit").has_applied_amount(cents(0)))

    result = run(story)
    assert failure_details(result.steps[-1]) == (
        "deposit applied amount",
        "$0.00",
        "missing 'deposit'",
    )


def test_failure_keeps_history_order_and_identifies_invalid_expected_edits() -> None:
    jo, maya = member("Jo", id=1), member("Maya", id=2)

    on, at = day("2026-11-07"), instant("2026-11-07 12:00Z")

    @scenario(id="test.history", start=circle("Home", members=(jo, maya)))
    def story() -> Steps:
        """Two payments at noon followed by an incorrect history expectation."""
        first = jo.pays(maya, cents(1), id="1", on=on).recorded_by(jo, at=at)
        second = jo.pays(maya, cents(2), id="2", on=on).recorded_by(maya, at=at)
        invalid = jo.pays(jo, cents(3), id="3", on=on).recorded_by(jo, at=at)
        yield first
        yield second
        yield expect(group.has_history(second, first, invalid))

    result = run(story)
    assert not result.passed
    label, expected, observed = failure_details(result.steps[-1])
    assert label == "Edit history"
    assert expected.startswith("2: Jo to Maya") and "1: Jo to Maya" in expected
    assert "invalid edit: A payment needs two distinct members." in expected
    assert observed.startswith("1: Jo to Maya") and "2: Jo to Maya" in observed
    assert "recorder Maya, 2026-11-07T12:00:00Z" in observed
    assert "3: Jo to Jo" not in observed


def test_payment_history_keeps_member_notes_and_forgiveness_separate_from_commentary() -> None:
    ana, bo, cy = member("Ana", id=1), member("Bo", id=2), member("Cy", id=3)
    on, at = day("2026-11-07"), instant("2026-11-07 12:00Z")
    bill = ana.pays_for("bill", dollars(5), on=on, split={bo: 1}).recorded_by(ana, at=at)
    part = bo.pays(ana, dollars(4), on=on, id="part", note="Cash").recorded_by(bo, at=at)
    rest = ana.forgives(bo, dollars(1), on=on, id="rest", note="My treat").recorded_by(cy, at=at)

    @scenario(id="test.payment_notes", start=circle("Club", members=(ana, bo, cy)))
    def story() -> Steps:
        """The recorder can differ from the member forgiving the debt."""
        yield bill
        yield part
        yield (
            ana.forgives(bo, dollars(2), on=on, id="rest")
            .recorded_by(cy, at=at)
            .expect_rejection(because="Forgiveness exceeds the current debt or available credit.")
        )
        yield rest.with_commentary("Cy enters it for Ana.")
        yield expect(
            group.has_history(bill, part, rest),
            payment("part").is_ordinary(),
            payment("part").has_note("Cash"),
            payment("rest").records_forgiveness(),
            payment("rest").was_recorded_by(cy, at=at),
            payment("rest").has_note("My treat"),
            group.payments_total(dollars(5), sender=bo, recipient=ana),
        )

    result = run(story)
    assert result.passed, render_failure(result)
    assert result.attempts[-1].commentary == "Cy enters it for Ana."
    assert result.final[None].history[-1] == rest
    trace = render_trace(result)
    assert (
        "Cy tried to record that Ana forgave $2.00 of Bo’s debt on 2026-11-07 "
        "(2026-11-07T12:00:00Z) — rejected as expected" in trace
    )
    assert "rest: Ana forgave $1.00 of Bo’s debt" in trace
    assert "Payment note: 'My treat' (recorder Cy" in trace
    assert "rest payment kind: forgiveness" in trace
    assert "rest original recorder: Cy at 2026-11-07T12:00:00Z" in trace


def test_missing_payment_note_is_reported_separately_from_missing_payment() -> None:
    @scenario(id="test.no_note", start=home_utilities_settled)
    def story() -> Steps:
        """The utilities payment has no note."""
        yield expect(payment("utilities").has_note(None), payment("utilities").has_note("Cash"))

    result = run(story)
    assert failure_details(result.steps[-1]) == ("utilities payment note", "'Cash'", "No note")


def test_failure_distinguishes_an_existing_one_off_split_from_a_missing_bill() -> None:
    jo, maya = member("Jo", id=1), member("Maya", id=2)

    on, at = day("2026-11-07"), instant("2026-11-07 12:00Z")

    @scenario(id="test.split", start=circle("Home", members=(jo, maya)))
    def story() -> Steps:
        """An existing bill lacks the expected named split."""
        yield maya.pays_for("paint", cents(200), on=on, split={jo: 1}).recorded_by(maya, at=at)
        yield expect(expense("paint").uses_definition(named_split("repairs").definition("winter")))

    result = run(story)
    assert not result.passed
    assert failure_details(result.steps[-1]) == (
        "paint split definition",
        "repairs/winter",
        "One-off split",
    )


def test_failed_settlement_identifies_members_with_the_same_name() -> None:
    first, second = member("Alex", id=1), member("Alex", id=2)

    @scenario(id="test.names", start=circle("Home", members=(first, second)))
    def story() -> Steps:
        """Only the first Alex paid."""
        yield first.pays_for(
            "paint", cents(500), on=day("2026-11-07"), split={second: 1}
        ).recorded_by(first, at=instant("2026-11-07 12:00Z"))
        yield expect(group.everyone_is_settled())

    result = run(story)
    subject, expected, actual = failure_details(result.steps[-1])
    assert subject == "Group balances"
    assert expected == "Alex (ID 1) is settled, Alex (ID 2) is settled"
    assert actual == "Alex (ID 1) can collect $5.00, Alex (ID 2) owes $5.00"
    assert actual in render_failure(result)
