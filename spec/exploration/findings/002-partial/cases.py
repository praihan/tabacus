"""A partial payment can create an exact tie between two shortest plans."""

from casebook import Steps, circle, day, dollars, expect, group, instant, member, scenario, transfer

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev = member("Cy", id=3), member("Dev", id=4)
friends = circle("Friends", members=(ana, bo, cy, dev))
saturday = day("2026-10-10")


def _orders() -> Steps:
    """Start with one unambiguous recipient for each sender."""
    yield dev.pays_for("coffee", dollars(10), on=saturday, split={ana: 1}).recorded_by(
        dev, at=instant("2026-10-10 09:00Z")
    )
    yield cy.pays_for("lunch", dollars(20), on=saturday, split={bo: 1}).recorded_by(
        cy, at=instant("2026-10-10 12:00Z")
    )
    yield expect(group).suggests(transfer(ana, dev, dollars(10)), transfer(bo, cy, dollars(20)))


def _half_payment() -> Steps:
    yield from _orders()
    yield bo.pays(cy, dollars(10), on=saturday, id="half").recorded_by(
        bo, at=instant("2026-10-10 13:00Z")
    )
    yield expect(ana).owes(dollars(10))
    yield expect(group).suggests(transfer(ana, cy, dollars(10)), transfer(bo, dev, dollars(10)))


@scenario(id="settlement.half_payment_changes_both_recipients", start=friends)
def case_half_payment() -> Steps:
    """Bo pays half his lunch bill and Ana's coffee payment switches from Dev to Cy."""
    yield from _half_payment()


@scenario(id="settlement.below_half_keeps_recipients", start=friends)
def case_below_half() -> Steps:
    """Paying $9 instead of $10 leaves both original recipients in place."""
    yield from _orders()
    yield bo.pays(cy, dollars(9), on=saturday, id="part").recorded_by(
        bo, at=instant("2026-10-10 13:00Z")
    )
    yield expect(group).suggests(transfer(ana, dev, dollars(10)), transfer(bo, cy, dollars(11)))


@scenario(id="settlement.full_lunch_payment_leaves_coffee", start=friends)
def case_full_payment() -> Steps:
    """Paying the full $20 leaves only Ana's original coffee payment."""
    yield from _orders()
    yield bo.pays(cy, dollars(20), on=saturday, id="full").recorded_by(
        bo, at=instant("2026-10-10 13:00Z")
    )
    yield expect(group).suggests(transfer(ana, dev, dollars(10)))


@scenario(id="settlement.original_coffee_recipient_after_half_payment", start=friends)
def case_original_coffee_recipient() -> Steps:
    """Ana follows her original instruction and Bo can finish paying Cy."""
    yield from _half_payment()
    yield ana.pays(dev, dollars(10), on=saturday, id="coffee-paid").recorded_by(
        ana, at=instant("2026-10-10 14:00Z")
    )
    yield expect(group).suggests(transfer(bo, cy, dollars(10)))
    yield bo.pays(cy, dollars(10), on=saturday, id="lunch-rest").recorded_by(
        bo, at=instant("2026-10-10 15:00Z")
    )
    yield expect(group).everyone_is_settled()
