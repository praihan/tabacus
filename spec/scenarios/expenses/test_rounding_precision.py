"""Compare exact remainders on each receipt before combining balances.

Related design

- [Proportional shares](../../design/splits.md#rounding)
- [Member order](../../design/groups.md#identity)
"""

from casebook import (
    ActionStep,
    Member,
    Money,
    Steps,
    cents,
    circle,
    day,
    equal_weights,
    expect,
    expense,
    group,
    instant,
    member,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya

ana, bo, cy = member("Ana", id=1), member("Bo", id=3), member("Cy", id=5)


@scenario(id="expenses.tied_unequal_weights", start=circle("Small order", members=(ana, bo, cy)))
def case_tied_unequal_weights() -> Steps:
    """On six shirts with a $10 setup fee all three fractions tie at two thirds."""
    setup = expense("setup")
    yield (
        cy.pays_for(setup.id, cents(1_000), on=day("2026-12-12"), split={ana: 4, bo: 1, cy: 1})
        .recorded_by(cy, at=instant("2026-12-12 12:00Z"))
        .focus_on(ana)
    )
    yield expect(
        setup.has_shares({ana: cents(667), bo: cents(167), cy: cents(166)}),
        group.suggests(
            suggested_payment(ana, cy, cents(667)), suggested_payment(bo, cy, cents(167))
        ),
    )


shopping = circle("Household shopping", members=(maya, jo))


def _purchase(name: str, payer: Member, price: Money, shares: dict[Member, Money]) -> ActionStep:
    item = expense(name)
    return (
        payer.pays_for(item.id, price, on=day("2026-12-12"), split=equal_weights(maya, jo))
        .recorded_by(maya, at=instant("2026-12-12 18:00Z"))
        .expect(item.has_shares(shares))
    )


@scenario(id="expenses.round_each_receipt", start=shopping)
def case_round_each_receipt() -> Steps:
    """Two $4.99 entries leave Maya owing Jo one cent."""
    # Maya's lower ID gives her the extra cent on both receipts.
    shares = {maya: cents(250), jo: cents(249)}
    yield _purchase("dish-soap", maya, cents(499), shares)
    yield _purchase("laundry-detergent", jo, cents(499), shares).focus_on(maya)
    yield expect(
        group.has_balances({maya: cents(-1), jo: cents(1)}),
        group.suggests(suggested_payment(maya, jo, cents(1))),
    )


@scenario(id="expenses.offsetting_receipts", start=shopping)
def case_offsetting_receipts() -> Steps:
    """At $5 per item the separate entries leave both housemates settled."""
    shares = {maya: cents(250), jo: cents(250)}
    yield _purchase("dish-soap", maya, cents(500), shares)
    yield _purchase("laundry-detergent", jo, cents(500), shares)
    yield expect(group.everyone_is_settled(), group.suggests())
