"""Money and balance-direction checks in the Casebook authoring API."""

import pytest

from scenarios.casebook import Money, cents, dollars, expect, run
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


def test_same_amount_in_the_wrong_direction_fails() -> None:
    circle = run(september_rent_due)
    with pytest.raises(AssertionError, match=r"observed 'Maya can collect \$400\.00'"):
        expect(maya).owes(dollars(400)).check(circle)
    with pytest.raises(AssertionError, match=r"observed 'Jo owes \$400\.00'"):
        expect(jo).can_collect(dollars(400)).check(circle)
