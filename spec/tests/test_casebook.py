"""Regression tests for Casebook's runner and diagnostics."""

import pytest

from rent_correction import rent_correction
from scenarios.casebook import Scenario, Steps, cents, dollars, expect, group, run, scenario
from scenarios.cases.splits.test_corrections import case_correct_settled_rent
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import (
    jo_pays_rent,
    rent_payment,
    september_rent_due,
    settled_september_rent,
)
from tabacus import RuleViolation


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
    expected = run(settled_september_rent)
    assert run(pay_rent) == expected
    assert run(pay_rent) == expected
    assert starts == ["started", "started"]


def test_generator_stops_at_the_first_failed_expectation() -> None:
    @scenario(id="test.stop_here", start=september_rent_due)
    def stop_here() -> Steps:
        """Stop while Jo still owes rent."""
        yield expect(jo).is_settled()
        pytest.fail("The runner advanced past the failed expectation.")

    with pytest.raises(AssertionError, match=r"(?s)Jo owes \$400\.00.*test.stop_here, step 1"):
        run(stop_here)


def test_invalid_action_built_by_generator_reports_its_step() -> None:
    @scenario(id="test.invalid_payment", start=september_rent_due)
    def invalid_payment() -> Steps:
        """Jo cannot pay herself."""
        yield expect(jo).owes(dollars(400))
        yield jo.pays(jo, cents(1), on="2026-10-01", id="self").recorded_by(
            jo, at="2026-10-01T17:00:00Z"
        )

    with pytest.raises(
        RuleViolation, match=r"(?s)two distinct members.*test.invalid_payment, step 2"
    ):
        run(invalid_payment)


def test_expectations_observe_the_snapshot_at_their_step() -> None:
    premature_settlement = Scenario(
        id="test.premature_settlement",
        title="A future payment cannot settle an earlier snapshot",
        start=september_rent_due,
        steps=(
            expect(jo).is_settled(),
            jo_pays_rent.recorded_by(jo, at="2026-10-01T17:00:00Z"),
        ),
    )
    with pytest.raises(
        AssertionError, match=r"(?s)Jo owes \$400\.00.*test.premature_settlement, step 1"
    ):
        run(premature_settlement)


def test_payment_expectations_check_the_actual_amount_and_recorder() -> None:
    snapshot = run(september_rent_due)
    recorded = run(settled_september_rent)
    with pytest.raises(AssertionError, match="missing"):
        expect(rent_payment).has_amount(dollars(400)).check(snapshot)
    with pytest.raises(AssertionError, match=r"found \$400\.00"):
        expect(rent_payment).has_amount(dollars(399)).check(recorded)
    with pytest.raises(AssertionError, match="found Jo"):
        expect(rent_payment).was_recorded_by(maya).check(recorded)


def test_casebook_reproduces_the_model_rent_example_including_its_history() -> None:
    settled, corrected = rent_correction()
    assert run(settled_september_rent) == settled
    assert run(case_correct_settled_rent) == corrected


def test_rejection_expectations_require_a_rule_violation_with_the_requested_reason() -> None:
    circle = run(september_rent_due)

    with pytest.raises(AssertionError, match="Expected Home to reject"):
        expect(group).rejects(
            lambda: jo_pays_rent.recorded_by(jo, at="2026-10-01T17:00:00Z"),
            because="This is actually a valid payment.",
        ).check(circle)

    with pytest.raises(AssertionError, match="A payment needs two distinct members"):
        expect(group).rejects(
            lambda: jo.pays(jo, cents(1), on="2026-09-29", id="self").recorded_by(
                jo, at="2026-10-01T17:00:00Z"
            ),
            because="A different rule.",
        ).check(circle)
