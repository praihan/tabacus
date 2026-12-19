"""Reporting renders the observations and snapshots captured in a RunResult."""

from typing import TYPE_CHECKING

import pytest

from casebook import (
    Steps,
    cents,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    expense,
    group,
    instant,
    member,
    named_split,
    payment,
    scenario,
)
from casebook.declaration.expectations import BalanceEquals
from casebook.execution import run
from casebook.reporting import failure_details, render_failure
from casebook.results import (
    AttemptResult,
    CheckResult,
    Groups,
    Location,
    Rejected,
    RunResult,
    Snapshot,
)


def test_render_a_result_without_running_a_story() -> None:
    jo = member("Jo", id=1)
    maya = member("Maya", id=2)
    empty = frozendict()
    state = Snapshot("Home", frozendict({jo: cents(-1), maya: cents(1)}), (), empty, (), ())
    groups: Groups = frozendict({None: state})
    location = Location("test.trace", "scenario", 1, None)
    check = BalanceEquals(jo, cents(0))
    if TYPE_CHECKING:
        # Both values must be money even when they agree with each other.
        CheckResult(location, (check, 0, 0), state)  # ty: ignore[invalid-argument-type]
        CheckResult(location, (check, cents(0), 0), state)  # ty: ignore[invalid-argument-type]
    step = CheckResult(location, (check, cents(0), cents(-1)), state)
    trace = render_failure(RunResult("test.trace", "Jo has a balance.", groups, (step,)))
    assert "[Home] step 1" in trace
    assert "observed 'Jo owes $0.01'" in trace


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


def test_boolean_weight_in_expected_history_cannot_match_one_recorded_share() -> None:
    jo = member("Jo", id=1)
    terms = named_split("rent").definition("september")
    on, at = day("2026-09-01"), instant("2026-09-01 09:00Z")
    recorded = terms.starts_on(on, weights={jo: 1}).recorded_by(jo, at=at)
    expected = terms.starts_on(on, weights={jo: True}).recorded_by(jo, at=at)

    @scenario(id="test.boolean_weight_history", start=circle("Home", members=(jo,)))
    def story() -> Steps:
        """Compare a recorded share of one with an expected boolean weight."""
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
        yield parking.charge(
            dollars(80),
            on=day("2026-09-12"),
            paid_by={jo: dollars(60), maya: dollars(20)},
            split=equal_shares(jo, maya),
        ).recorded_by(jo, at=instant("2026-09-12 18:00Z"))
        yield (
            parking.correct_charge(dollars(90))
            .recorded_by(maya, at=instant("2026-09-13 10:00Z"))
            .expect_rejection(
                because="Payer amounts total 8000 cents. The expense charge is 9000 cents."
            )
        )
        yield parking.correct_charge(
            dollars(90), paid_by={jo: dollars(70), maya: dollars(20)}
        ).recorded_by(maya, at=instant("2026-09-13 10:05Z"))
        yield expect(maya.owes(dollars(45)))
        pytest.fail("The runner resumed after the wrong balance.")

    result = run(story)
    _, refusal, correction, failure = result.steps
    assert isinstance(refusal, AttemptResult)
    assert refusal.passed and isinstance(refusal.observation, Rejected)
    assert refusal.before == refusal.after
    assert refusal.after.expenses[parking.id].charge == dollars(80)
    assert correction.passed and not failure.passed
    assert correction.after == failure.before == failure.after == result.final[None]
    bill = result.final[None].expenses[parking.id]
    assert bill.shares[maya] == dollars(45)
    assert bill.paid_by[maya] == dollars(20)

    text = render_failure(result)
    heading = text.splitlines()[0]
    assert story.id in heading
    assert story.title in heading
    assert result.description and result.description not in text
    assert "on 2026-09-12" in text and "recorder Jo, 2026-09-12T18:00:00Z" in text
    assert "rejected as expected" in text and "correct charge to $90.00" in text
    assert "Expected 'Maya owes $45.00', observed 'Maya owes $25.00'." in text
    assert "parking: Maya's share $45.00, paid $20.00." in text


def test_failure_distinguishes_missing_payments_from_a_zero_amount() -> None:
    jo, maya = member("Jo", id=1), member("Maya", id=2)

    @scenario(id="test.missing", start=circle("Home", members=(jo, maya)))
    def story() -> Steps:
        """No payment was recorded."""
        yield expect(payment("deposit").has_amount(cents(0)))

    result = run(story)
    assert failure_details(result.steps[-1]) == ("deposit amount", "$0.00", "missing 'deposit'")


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
