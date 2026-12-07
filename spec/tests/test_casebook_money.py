"""Money and balance-direction checks in the Casebook authoring API."""

import pytest

from scenarios.casebook import Money, Steps, cents, dollars, expect, group, scenario
from scenarios.casebook.declaration.steps import Check
from scenarios.casebook.execution import run
from scenarios.casebook.reporting import render_failure
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import september_rent_due


def test_money_constructors_agree_on_signed_whole_cents() -> None:
    assert dollars(5) == cents(500)
    assert dollars(-1) == Money(cents=-100)
    assert cents(1) != dollars(1)


def test_booleans_cannot_become_money() -> None:
    for value in (True, False):
        with pytest.raises(TypeError, match="boolean"):
            dollars(value)
        with pytest.raises(TypeError, match="boolean"):
            cents(value)
        with pytest.raises(TypeError, match="boolean"):
            Money(cents=value)


@pytest.mark.parametrize("amount", [cents(0), cents(-1)])
def test_directional_expectations_require_a_positive_amount(amount: Money) -> None:
    for check in (expect(jo).owes, expect(jo).can_collect):
        with pytest.raises(ValueError, match="require a positive amount"):
            check(amount)


@pytest.mark.parametrize(
    ("check", "observed"),
    [
        (expect(maya).owes(dollars(400)), "observed 'Maya can collect $400.00'"),
        (expect(jo).can_collect(dollars(400)), "observed 'Jo owes $400.00'"),
        (expect(group).everyone_is_settled(), "Maya can collect $400.00, Jo owes $400.00"),
    ],
)
def test_balance_failures_report_the_observed_position(check: Check, observed: str) -> None:
    @scenario(id="test.balance_direction", start=september_rent_due)
    def story() -> Steps:
        """Read the balances before Jo pays."""
        yield check

    result = run(story)
    assert not result.passed
    assert observed in render_failure(result)
