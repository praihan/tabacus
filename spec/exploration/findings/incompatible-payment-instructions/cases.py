"""Either original pastry reimbursement fits a shortest plan. Both together cost Ana a transfer."""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    expect,
    expense,
    group,
    instant,
    member,
    payment,
    scenario,
    step,
    transfer,
)
from casebook.declaration.vocabulary import Member, Transfer

ana, bo, cy, dev, eli = tuple(
    member(n, id=i) for i, n in enumerate(("Ana", "Bo", "Cy", "Dev", "Eli"), 1)
)
bakery = circle("Bakery order", members=(ana, bo, cy, dev, eli))
saturday = day("2026-12-12")
initial = (
    transfer(ana, dev, dollars(10)),
    transfer(ana, eli, dollars(30)),
    transfer(bo, dev, dollars(10)),
    transfer(cy, dev, dollars(10)),
)
live = (
    transfer(ana, dev, dollars(20)),
    transfer(bo, dev, dollars(10)),
    transfer(cy, eli, dollars(10)),
)


@step
def order() -> Steps:
    cake = expense("bakery")
    yield cake.charge(
        dollars(60),
        on=saturday,
        paid_by={dev: dollars(30), eli: dollars(30)},
        split={ana: 4, bo: 1, cy: 1},
    ).recorded_by(dev, at=instant("2026-12-12 10:00Z"))
    yield expect(
        cake.has_shares({ana: dollars(40), bo: dollars(10), cy: dollars(10)}),
        group.suggests(*initial),
    )


@step
def bank() -> Steps:
    yield ana.pays(eli, dollars(20), on=saturday, id="cake-installment").recorded_by(
        ana, at=instant("2026-12-12 11:00Z")
    )
    yield expect(
        ana.owes(dollars(20)),
        group.suggests(*live),
    )


@step
def pastry(who: Member, ref: str, minute: int) -> Steps:
    yield who.pays(dev, dollars(10), on=saturday, id=ref).recorded_by(
        who, at=instant(f"2026-12-12 12:{minute:02}Z")
    )
    yield expect(payment(ref).has_amount(dollars(10)))


def settle(plan: tuple[Transfer, ...]) -> Steps:
    for i, leg in enumerate(plan):
        yield expect(group.suggests(*plan[i:]))
        yield leg.sender.pays(leg.recipient, leg.amount, on=saturday, id=f"rest-{i}").recorded_by(
            leg.sender, at=instant(f"2026-12-12 13:0{i}Z")
        )
    yield expect(group.everyone_is_settled())


@scenario(id="bakery.bo_keeps_dev", start=bakery)
def case_bo_pays_dev() -> Steps:
    """Bo can keep his written instruction and the group settles with three further payments."""
    yield order()
    yield bank()
    yield pastry(bo, "bo-pastry", 0).focus_on(ana)
    yield from settle((transfer(ana, dev, dollars(20)), transfer(cy, eli, dollars(10))))
    yield expect(
        group.has_payment_count(3, after=payment("cake-installment")),
        group.has_payment_count(1, sender=ana, after=payment("cake-installment")),
    )


@scenario(id="bakery.cy_keeps_dev", start=bakery)
def case_cy_pays_dev() -> Steps:
    """Cy can keep his written instruction instead, with Bo paying Eli."""
    yield order()
    yield bank()
    yield pastry(cy, "cy-pastry", 0)
    yield from settle((transfer(ana, dev, dollars(20)), transfer(bo, eli, dollars(10))))
    yield expect(
        group.has_payment_count(3, after=payment("cake-installment")),
        group.has_payment_count(1, sender=ana, after=payment("cake-installment")),
    )


@scenario(id="bakery.both_keep_dev", start=bakery)
def case_both_pay_dev() -> Steps:
    """When both pastry buyers pay Dev, Ana's final $20 requires two transfers."""
    yield order()
    yield bank()
    yield pastry(bo, "bo-pastry", 0)
    yield pastry(cy, "cy-pastry", 1).focus_on(ana)
    yield expect(ana.owes(dollars(20)))
    yield from settle((transfer(ana, dev, dollars(10)), transfer(ana, eli, dollars(10))))
    yield expect(
        group.has_payment_count(4, after=payment("cake-installment")),
        group.has_payment_count(2, sender=ana, after=payment("cake-installment")),
    )


@scenario(id="bakery.no_installment", start=bakery)
def case_without_installment() -> Steps:
    """If no installment was sent, all the original suggestions can be followed in full."""
    yield order()
    yield pastry(bo, "bo-pastry", 0)
    yield pastry(cy, "cy-pastry", 1)
    yield from settle((transfer(ana, dev, dollars(10)), transfer(ana, eli, dollars(30))))


dia = member("Dia", id=6)
larger_order = circle("Three pastry boxes", members=(ana, bo, cy, dev, eli, dia))


def two_of_three_pay() -> Steps:
    cake = expense("cake-and-three-boxes")
    yield cake.charge(
        dollars(80),
        on=saturday,
        paid_by={dev: dollars(40), eli: dollars(40)},
        split={ana: 5, bo: 1, cy: 1, dia: 1},
    ).recorded_by(dev, at=instant("2026-12-12 10:00Z"))
    yield expect(
        group.suggests(
            transfer(ana, dev, dollars(10)),
            transfer(ana, eli, dollars(40)),
            transfer(bo, dev, dollars(10)),
            transfer(cy, dev, dollars(10)),
            transfer(dia, dev, dollars(10)),
        )
    )
    yield ana.pays(eli, dollars(30), on=saturday, id="cake-installment").recorded_by(
        ana, at=instant("2026-12-12 11:00Z")
    )
    yield pastry(bo, "bo-pastry", 0)
    yield pastry(cy, "cy-pastry", 1)
    yield expect(group.suggests(transfer(ana, dev, dollars(20)), transfer(dia, eli, dollars(10))))


@scenario(id="bakery.dia_refreshes", start=larger_order)
def case_dia_refreshes() -> Steps:
    """After Bo and Cy pay Dev, Dia can use the refreshed list and finish in one payment each."""
    yield from two_of_three_pay()
    yield from settle((transfer(ana, dev, dollars(20)), transfer(dia, eli, dollars(10))))
    yield expect(
        group.has_payment_count(4, after=payment("cake-installment")),
        group.has_payment_count(1, sender=ana, after=payment("cake-installment")),
    )


@scenario(id="bakery.dia_uses_note", start=larger_order)
def case_dia_uses_note() -> Steps:
    """Any two written pastry payments can be kept. Keeping all three costs Ana one extra."""
    yield from two_of_three_pay()
    yield pastry(dia, "dia-pastry", 2)
    yield from settle((transfer(ana, dev, dollars(10)), transfer(ana, eli, dollars(10))))
    yield expect(
        group.has_payment_count(5, after=payment("cake-installment")),
        group.has_payment_count(2, sender=ana, after=payment("cake-installment")),
    )
