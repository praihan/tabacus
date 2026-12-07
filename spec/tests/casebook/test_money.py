"""Money and balance-direction checks in the Casebook authoring API."""

import pytest

from casebook import Money, Steps, cents, dollars, expect, group, scenario
from casebook.declaration.steps import Check
from casebook.execution import run
from casebook.reporting import render_failure

from .home_and_studio import home_utilities_due, jo, maya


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
        (expect(maya).owes(dollars(40)), "observed 'Maya can collect $40.00'"),
        (expect(jo).can_collect(dollars(40)), "observed 'Jo owes $40.00'"),
        (expect(group).everyone_is_settled(), "Maya can collect $40.00, Jo owes $40.00"),
    ],
)
def test_balance_failures_report_the_observed_position(check: Check, observed: str) -> None:
    @scenario(id="test.balance_direction", start=home_utilities_due)
    def story() -> Steps:
        """Read the balances before Jo pays."""
        yield check

    result = run(story)
    assert not result.passed
    assert observed in render_failure(result)
