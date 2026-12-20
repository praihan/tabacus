"""The gear bill arrives after Gus settles. Everyone else can still follow the first list."""

from casebook import (
    RecordedAction,
    Steps,
    Transfer,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    expense,
    group,
    instant,
    member,
    payment,
    scenario,
    transfer,
)

ana, bo, cy = member("Ana", id=1), member("Bo", id=2), member("Cy", id=3)
dev, eli, flo = member("Dev", id=4), member("Eli", id=5), member("Flo", id=6)
gus = member("Gus", id=7)
club = circle("Ski club", members=(ana, bo, cy, dev, eli, flo, gus))
saturday = day("2026-11-14")
passes = expense("passes")
gear = expense("gear")
early = payment("gus")
cards = {dev: dollars(85), eli: dollars(95), flo: dollars(10)}
original = (
    transfer(ana, dev, dollars(5)),
    transfer(ana, eli, dollars(55)),
    transfer(bo, dev, dollars(60)),
    transfer(bo, flo, dollars(10)),
    transfer(cy, eli, dollars(40)),
)
revised = (
    transfer(ana, flo, dollars(85)),
    transfer(bo, eli, dollars(95)),
    transfer(cy, dev, dollars(65)),
)
rentals = tuple(transfer(s, flo, dollars(25)) for s in (ana, bo, cy))


def gear_added() -> Steps:
    """The friends have the original list and one recorded payment when Flo enters the rental."""
    yield passes.charge(
        dollars(190), on=saturday, paid_by=cards, split={ana: 6, bo: 7, cy: 4, gus: 2}
    ).recorded_by(dev, at=instant("2026-11-14 16:00Z"))
    yield expect(
        passes.has_contributions(cards),
        passes.has_shares({ana: dollars(60), bo: dollars(70), cy: dollars(40), gus: dollars(20)}),
        group.suggests(*original, transfer(gus, dev, dollars(20))),
    )
    yield gus.pays(dev, dollars(20), on=saturday, id=early.id).recorded_by(
        gus, at=instant("2026-11-14 16:05Z")
    )
    yield expect(gus.is_settled(), group.suggests(*original))
    yield flo.pays_for(
        gear.id, dollars(75), on=saturday, split=equal_shares(ana, bo, cy)
    ).recorded_by(flo, at=instant("2026-11-14 16:10Z"))
    yield expect(
        gear.has_shares(dict.fromkeys((ana, bo, cy), dollars(25))),
        group.has_balances(
            {
                ana: dollars(-85),
                bo: dollars(-95),
                cy: dollars(-65),
                dev: dollars(65),
                eli: dollars(95),
                flo: dollars(85),
                gus: dollars(0),
            }
        ),
        group.suggests(*revised),
    )


def send(row: Transfer, minute: int) -> RecordedAction:
    return row.sender.pays(row.recipient, row.amount, on=saturday, id=f"club-{minute}").recorded_by(
        row.sender, at=instant(f"2026-11-14 16:{minute}Z")
    )


def finish(*remaining: Transfer) -> Steps:
    """Everyone follows the current list to the end."""
    for i, row in enumerate(remaining):
        yield expect(group.suggests(*remaining[i:]))
        yield send(row, 30 + i)


def totals(count: int) -> Steps:
    """Compare only the work still to do when Flo enters the rental."""
    yield expect(
        group.has_payment_count(count, after=early),
        group.has_payment_total(dollars(245), after=early),
        group.has_payment_total(dollars(85), after=early, sender=ana),
        group.has_payment_total(dollars(95), after=early, sender=bo),
        group.has_payment_total(dollars(65), after=early, sender=cy),
        group.has_payment_total(dollars(65), after=early, recipient=dev),
        group.has_payment_total(dollars(95), after=early, recipient=eli),
        group.has_payment_total(dollars(85), after=early, recipient=flo),
        group.has_payment_total(dollars(265)),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="gear.original", start=club)
def case_original() -> Steps:
    """The friends finish the old list and pay for rentals in eight more transfers."""
    yield from gear_added()
    yield send(original[0], 20).focus_on(ana)
    for i, row in enumerate(original[1:]):
        yield send(row, 21 + i)
    yield expect(
        group.has_payment_count(5, after=early),
        group.has_payment_total(dollars(170), after=early),
        ana.owes(dollars(25)),
        bo.owes(dollars(25)),
        cy.owes(dollars(25)),
        flo.can_collect(dollars(75)),
    )
    yield from finish(*rentals)
    yield from totals(8)


@scenario(id="gear.refresh", start=club)
def case_refresh() -> Steps:
    """Checking the new list before anyone else pays takes only three more transfers."""
    yield from gear_added()
    yield send(revised[0], 20).focus_on(ana)
    yield from finish(*revised[1:])
    yield from totals(3)


@scenario(id="gear.five", start=club)
def case_five() -> Steps:
    """After Ana follows just the old $5 instruction the group still needs four payments."""
    yield from gear_added()
    yield send(original[0], 20).focus_on(ana)
    yield from finish(
        transfer(ana, dev, dollars(60)),
        transfer(ana, flo, dollars(20)),
        transfer(bo, eli, dollars(95)),
        transfer(cy, flo, dollars(65)),
    )
    yield from totals(5)


@scenario(id="gear.contacts", start=club)
def case_contacts() -> Steps:
    """Five new amounts let everyone keep their old recipients."""
    yield from gear_added()
    yield send(transfer(ana, dev, dollars(55)), 20).focus_on(ana)
    yield send(transfer(ana, eli, dollars(30)), 21)
    yield from finish(
        transfer(bo, dev, dollars(10)),
        transfer(bo, flo, dollars(85)),
        transfer(cy, eli, dollars(65)),
    )
    yield from totals(5)
