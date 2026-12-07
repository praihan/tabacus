"""Regression tests for the Casebook run contract and model adapter."""

from dataclasses import replace

import pytest

from rent_correction import rent_correction
from scenarios.casebook import (
    Fixture,
    Steps,
    cents,
    circle,
    dollars,
    equal_shares,
    expect,
    expense,
    group,
    scenario,
)
from scenarios.casebook.declaration.steps import BalanceEquals, Check
from scenarios.casebook.execution import run
from scenarios.casebook.execution.tabacus import Ledger
from scenarios.casebook.reporting import render_failure
from scenarios.casebook.results import Accepted, Comparison, Missing, Rejected
from scenarios.cases.expenses.test_multiple_payers import case_correct_shared_parking_charge, leo
from scenarios.cases.splits.test_corrections import case_correct_settled_rent
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import (
    jo_pays_rent,
    rent_payment,
    september_rent_due,
    settled_september_rent,
)


def test_generator_scenario_keeps_its_metadata_and_starts_fresh_each_run() -> None:
    starts = []

    @scenario(id="test.pay_rent", start=september_rent_due)
    def pay_rent() -> Steps:
        """Jo pays her share."""
        starts.append("started")
        yield expect(jo).owes(dollars(400))
        yield jo_pays_rent.recorded_by(jo, at="2026-10-01T17:00:00Z")
        yield expect(jo).is_settled()

    assert pay_rent.title == "Jo pays her share."
    assert starts == []
    first = run(pay_rent)
    assert first.passed and first == run(pay_rent)
    assert first.final == run(settled_september_rent).final
    assert starts == ["started", "started"]


def test_generator_stops_at_the_first_failed_expectation() -> None:
    @scenario(id="test.stop_here", start=september_rent_due)
    def stop_here() -> Steps:
        """Stop while Jo still owes rent."""
        yield expect(jo).is_settled()
        pytest.fail("The runner advanced past the failed expectation.")

    result = run(stop_here)
    last = result.steps[-1]
    assert not result.passed and last.location.number == 1
    assert last.before is last.after
    assert last.observation == Comparison(cents(0), dollars(-400))
    assert "Jo owes $400.00" in render_failure(result)


def test_an_unexpected_rule_violation_is_a_failed_step() -> None:
    @scenario(id="test.invalid_payment", start=september_rent_due)
    def invalid_payment() -> Steps:
        """Jo cannot pay herself."""
        yield expect(jo).owes(dollars(400))
        yield jo.pays(jo, cents(1), on="2026-10-01", id="self").recorded_by(
            jo, at="2026-10-01T17:00:00Z"
        )

    result = run(invalid_payment)
    failure = result.steps[-1]
    assert not result.passed and failure.location.number == 2
    assert failure.observation == Rejected("A payment needs two distinct members.")
    assert failure.before is failure.after


@pytest.mark.parametrize(
    ("start", "check", "actual"),
    [
        (
            september_rent_due,
            expect(rent_payment).has_amount(dollars(400)),
            Missing(rent_payment.id),
        ),
        (settled_september_rent, expect(rent_payment).has_amount(dollars(399)), dollars(400)),
        (settled_september_rent, expect(rent_payment).was_recorded_by(maya), jo),
    ],
)
def test_payment_observations_report_actual_values(
    start: Fixture, check: Check, actual: object
) -> None:
    @scenario(id="test.payment", start=start)
    def story() -> Steps:
        """Read the payment in this fixture."""
        yield check

    result = run(story)
    observed = result.steps[-1].observation
    assert not result.passed and isinstance(observed, Comparison)
    assert observed.actual == actual


def test_casebook_reproduces_the_model_rent_example_including_its_history() -> None:
    settled, corrected = rent_correction()
    assert run(settled_september_rent).final[None] == Ledger(settled).snapshot
    assert run(case_correct_settled_rent).final[None] == Ledger(corrected).snapshot


@pytest.mark.parametrize("valid", [True, False], ids=["unexpected_acceptance", "wrong_reason"])
def test_failed_rejection_check_preserves_the_snapshot(valid: bool) -> None:
    action = jo.pays(maya if valid else jo, cents(1), on="2026-09-29", id="payment").recorded_by(
        jo, at="2026-10-01T17:00:00Z"
    )

    @scenario(id="test.rejection", start=september_rent_due)
    def story() -> Steps:
        """Test a different outcome from the real one."""
        yield expect(group).rejects(action, because="A different rule.")

    result = run(story)
    failure = result.steps[-1]
    assert not result.passed and failure.before is failure.after is result.final[None]
    assert "payment" not in failure.after.payments
    assert failure.observation == (
        Accepted(action) if valid else Rejected("A payment needs two distinct members.")
    )
    assert "A different rule." in render_failure(result)


def test_a_fixture_failure_identifies_its_own_step_and_group() -> None:
    zero = jo.pays(maya, cents(0), on="2026-09-29", id="zero").recorded_by(
        jo, at="2026-10-01T17:00:00Z"
    )
    bad = Fixture("test.zero", "Invalid setup", september_rent_due, (zero,))

    @scenario(id="test.setup_fails", start={"left": bad, "right": september_rent_due})
    def story() -> Steps:
        """Stop before opening the story."""
        pytest.fail("The story started after setup failed.")
        yield expect(jo).is_settled()

    result = run(story)
    failure = result.steps[-1]
    assert not result.passed and failure.location.phase == "fixture"
    assert (failure.location.story_id, failure.location.number, failure.location.group_key) == (
        "test.zero",
        1,
        "left",
    )
    assert result.initial["right"] is result.final["right"]
    assert "fixture test.zero, step 1" in render_failure(result)


def test_input_mappings_are_captured_before_execution() -> None:
    payers = {jo: dollars(60), maya: dollars(20)}
    split = dict(equal_shares(maya, leo))
    shares = {maya: dollars(40), leo: dollars(40)}
    parking = expense("parking")
    charge = parking.charge(dollars(80), on="2026-09-12", paid_by=payers, split=split).recorded_by(
        jo, at="2026-09-12T18:00:00Z"
    )
    check = expect(parking).has_shares(shares)
    payers.clear()
    split.clear()
    shares.clear()

    @scenario(id="test.frozen", start=circle("Parking", members=(jo, maya, leo)))
    def story() -> Steps:
        """The original values travel with each declaration."""
        yield charge
        yield check

    result = run(story)
    assert result.passed
    assert result.final[None].expenses["parking"].paid_by == {jo: dollars(60), maya: dollars(20)}


def test_failed_parking_trace_and_snapshots_come_from_the_same_run() -> None:
    story = case_correct_shared_parking_charge
    passing = run(story)
    refusal = passing.steps[5]
    assert passing.passed and refusal.passed and isinstance(refusal.observation, Rejected)
    assert refusal.before is refusal.after
    assert refusal.after.expenses["parking"].charge == dollars(80)

    def wrong_balance() -> Steps:
        for step in story.steps():
            if step == BalanceEquals(maya, dollars(-25)):
                yield expect(maya).owes(dollars(45))
                pytest.fail("The runner resumed after the wrong balance.")
            yield step

    result = run(replace(story, steps=wrong_balance))
    assert not result.passed and result.steps[-1].location.number == 12
    assert result.final == passing.final
    assert result.final[None].expenses["parking"].shares[maya] == dollars(45)
    assert result.final[None].expenses["parking"].paid_by[maya] == dollars(20)
    text = render_failure(result)
    assert "rejected as expected" in text and "correct charge to $90.00" in text
    assert "Expected 'Maya owes $45.00', observed 'Maya owes $25.00'." in text
    assert "parking: Maya's share $45.00, paid $20.00." in text


def test_python_errors_keep_their_traceback_and_location() -> None:
    @scenario(id="test.broken_author", start=september_rent_due)
    def story() -> Steps:
        """Surface the actual Python error."""
        yield expect(jo).owes(dollars(400))
        raise RuntimeError("broken helper")

    with pytest.raises(RuntimeError, match="broken helper") as error:
        run(story)
    assert "test.broken_author, step 2" in error.value.__notes__[0]
