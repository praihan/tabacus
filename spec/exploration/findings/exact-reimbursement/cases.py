"""A tie between shortest plans can displace exact reimbursements."""

from casebook import (
    CircleSpec,
    Member,
    Steps,
    cents,
    circle,
    day,
    dollars,
    expect,
    expense,
    group,
    instant,
    member,
    scenario,
    transfer,
)

ana, bo, cy = (member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy"), 1))
dev, eli = member("Dev", id=5), member("Eli", id=6)
last = member("Fran", id=11)
first = member("Fran", id=4)
saturday = day("2026-12-12")


def hike(fran: Member) -> CircleSpec:
    return circle("Hikers", members=(ana, bo, cy, dev, eli, fran))


def receipts(fran: Member) -> Steps:
    yield fran.pays_for("boots", dollars(100), on=saturday, split={ana: 1}).recorded_by(
        fran, at=instant("2026-12-12 10:00Z")
    )
    yield expect(group.suggests(transfer(ana, fran, dollars(100))))
    yield (
        expense("supplies")
        .charge(
            dollars(100),
            on=saturday,
            paid_by={dev: dollars(30), eli: dollars(70)},
            split={bo: 2, cy: 3},
        )
        .recorded_by(dev, at=instant("2026-12-12 11:00Z"))
        .focus_on(ana)
    )
    yield expect(
        group.has_balances(
            {
                ana: dollars(-100),
                bo: dollars(-40),
                cy: dollars(-60),
                dev: dollars(30),
                eli: dollars(70),
                fran: dollars(100),
            }
        )
    )


@scenario(id="boots.two_recipients", start=hike(last))
def case_two_recipients() -> Steps:
    """Ana covers the two supply cards while Bo and Cy reimburse Fran."""
    yield from receipts(last)
    yield expect(
        group.suggests(
            transfer(ana, dev, dollars(30)),
            transfer(ana, eli, dollars(70)),
            transfer(bo, last, dollars(40)),
            transfer(cy, last, dollars(60)),
        )
    )


@scenario(id="boots.direct", start=hike(first))
def case_direct() -> Steps:
    """With the lowest cardholder ID, Fran gets one payment from Ana."""
    yield from receipts(first)
    yield expect(
        group.suggests(
            transfer(ana, first, dollars(100)),
            transfer(bo, dev, dollars(30)),
            transfer(bo, eli, dollars(10)),
            transfer(cy, eli, dollars(60)),
        )
    )


dee, fran, gus, hal, ivy = (
    member(name, id=i) for i, name in ((4, "Dee"), (7, "Fran"), (8, "Gus"), (9, "Hal"), (10, "Ivy"))
)
outfitters = circle("Hikers", members=(ana, bo, cy, dee, eli, fran, gus, hal, ivy))
supplies = expense("supplies")


def equipment(correction: int) -> Steps:
    """Eli corrects the store total and the charge on his own card by the same number of cents."""
    morning = instant("2026-12-12 10:00Z")
    yield hal.pays_for("boots", dollars(70), on=saturday, split={ana: 1}).recorded_by(
        hal, at=morning
    )
    yield ivy.pays_for("pack", dollars(80), on=saturday, split={bo: 1}).recorded_by(ivy, at=morning)
    yield expect(group.suggests(transfer(ana, hal, dollars(70)), transfer(bo, ivy, dollars(80))))
    other_cards = {fran: dollars(40), gus: dollars(10)}
    yield supplies.charge(
        cents(8001), on=saturday, paid_by={eli: cents(3001), **other_cards}, split={cy: 11, dee: 5}
    ).recorded_by(eli, at=instant("2026-12-12 11:00Z"))
    yield expect(
        supplies.has_shares({cy: cents(5501), dee: dollars(25)}),
        group.suggests(
            transfer(ana, hal, dollars(70)),
            transfer(bo, ivy, dollars(80)),
            transfer(cy, eli, cents(501)),
            transfer(cy, fran, dollars(40)),
            transfer(cy, gus, dollars(10)),
            transfer(dee, eli, dollars(25)),
        ),
    )
    cards = {eli: cents(3001 - correction), **other_cards}
    yield (
        supplies.correct_charge(cents(8001 - correction), paid_by=cards)
        .recorded_by(eli, at=instant("2026-12-12 11:05Z"))
        .focus_on(ana, note="Only Cy and Dee used the supplies.")
    )
    yield expect(
        group.has_payment_count(0),
        ana.owes(dollars(70)),
        bo.owes(dollars(80)),
        hal.can_collect(dollars(70)),
        ivy.can_collect(dollars(80)),
        supplies.has_shares({cy: cents(5501 - correction), dee: dollars(25)}),
        supplies.has_contributions(cards),
    )


@scenario(id="equipment.one_cent", start=outfitters)
def case_one_cent() -> Steps:
    """All six suggested payments cross between purchases at exactly $80."""
    yield from equipment(1)
    yield expect(
        group.suggests(
            transfer(ana, eli, dollars(30)),
            transfer(ana, fran, dollars(40)),
            transfer(bo, gus, dollars(10)),
            transfer(bo, hal, dollars(70)),
            transfer(cy, ivy, dollars(55)),
            transfer(dee, ivy, dollars(25)),
        )
    )


@scenario(id="equipment.two_cents", start=outfitters)
def case_two_cents() -> Steps:
    """At $79.99 the boots and backpack are still reimbursed directly."""
    yield from equipment(2)
    yield expect(
        group.suggests(
            transfer(ana, hal, dollars(70)),
            transfer(bo, ivy, dollars(80)),
            transfer(cy, eli, cents(499)),
            transfer(cy, fran, dollars(40)),
            transfer(cy, gus, dollars(10)),
            transfer(dee, eli, dollars(25)),
        )
    )
