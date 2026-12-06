"""Regression tests for Casebook's runner and diagnostics."""

import pytest

from rent_correction import rent_correction
from scenarios.casebook import Scenario, dollars, expect, group, run
from scenarios.cases.splits.test_corrections import case_correct_settled_rent
from scenarios.fixtures.household import jo, maya
from scenarios.fixtures.rent import (
    jo_pays_rent,
    rent_payment,
    september_rent_due,
    settled_september_rent,
)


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
            lambda: jo.pays(jo, 1, on="2026-09-29", id="self").recorded_by(
                jo, at="2026-10-01T17:00:00Z"
            ),
            because="A different rule.",
        ).check(circle)
