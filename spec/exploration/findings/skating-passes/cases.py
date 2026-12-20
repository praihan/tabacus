"""Who should Bo pay if six friends want to finish in four transfers?"""

from casebook import (
    Fixture,
    Member,
    Steps,
    Transfer,
    circle,
    day,
    dollars,
    expect,
    group,
    instant,
    member,
    scenario,
    transfer,
)

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev = member("Cy", id=3), member("Dev", id=4)
eli, flo = member("Eli", id=5), member("Flo", id=6)
saturday = day("2026-11-07")
rink = Fixture(
    id="rink.purchases",
    title="Flo covers three passes. Dev and Eli cover lunch and skate rental for Cy.",
    start=circle("Skating", members=(ana, bo, cy, dev, eli, flo)),
    steps=(
        flo.pays_for("passes", dollars(30), on=saturday, split={ana: 1, bo: 2}).recorded_by(
            flo, at=instant("2026-11-07 10:00Z")
        ),
        eli.pays_for("skates", dollars(24), on=saturday, split={cy: 1}).recorded_by(
            eli, at=instant("2026-11-07 10:15Z")
        ),
        dev.pays_for("lunch", dollars(21), on=saturday, split={cy: 1}).recorded_by(
            dev, at=instant("2026-11-07 12:30Z")
        ),
    ),
)
passes = transfer(ana, flo, dollars(10))
lunch = transfer(cy, dev, dollars(21))
skates = transfer(cy, eli, dollars(24))


def bo_pays(recipient: Member) -> Steps:
    """Bo covers his full debt. Either recipient can still collect at least $20."""
    yield expect(
        group.has_balances(
            {
                ana: dollars(-10),
                bo: dollars(-20),
                cy: dollars(-45),
                dev: dollars(21),
                eli: dollars(24),
                flo: dollars(30),
            }
        ),
        group.suggests(passes, transfer(bo, flo, dollars(20)), lunch, skates),
    )
    yield (
        bo.pays(recipient, dollars(20), on=saturday, id="first")
        .recorded_by(bo, at=instant("2026-11-07 14:00Z"))
        .focus_on(ana)
    )
    yield expect(
        bo.is_settled(),
        ana.owes(dollars(10)),
        cy.owes(dollars(45)),
        group.has_payment_count(1),
        group.has_payment_total(dollars(20), sender=bo, recipient=recipient),
    )


def finish(*remaining: Transfer) -> Steps:
    for index, row in enumerate(remaining):
        yield expect(group.suggests(*remaining[index:]))
        yield row.sender.pays(
            row.recipient, row.amount, on=saturday, id=f"rest-{index}"
        ).recorded_by(row.sender, at=instant(f"2026-11-07 14:0{index + 1}Z"))
    yield expect(
        group.everyone_is_settled(),
        group.suggests(),
        group.has_payment_total(dollars(75)),
        group.has_payment_total(dollars(10), sender=ana),
        group.has_payment_total(dollars(45), sender=cy),
        group.has_payment_count(1, sender=bo),
        group.has_payment_count(2, sender=cy),
    )


@scenario(id="rink.flo", start=rink)
def case_flo() -> Steps:
    """Bo follows the suggestion. Ana settles with one $10 payment to Flo."""
    yield from bo_pays(flo)
    yield expect(flo.can_collect(dollars(10)), eli.can_collect(dollars(24)))
    yield from finish(passes, lunch, skates)
    yield expect(group.has_payment_count(4), group.has_payment_count(1, sender=ana))


@scenario(id="rink.eli", start=rink)
def case_eli() -> Steps:
    """Bo sends the same $20 to Eli. Ana now sends $6 to Dev and $4 to Eli."""
    yield from bo_pays(eli)
    yield expect(flo.can_collect(dollars(30)), eli.can_collect(dollars(4)))
    yield from finish(
        transfer(ana, dev, dollars(6)),
        transfer(ana, eli, dollars(4)),
        transfer(cy, dev, dollars(15)),
        transfer(cy, flo, dollars(30)),
    )
    yield expect(group.has_payment_count(5), group.has_payment_count(2, sender=ana))
