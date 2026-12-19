"""A penny on 28 shirts decides which two buyers pay each of three volunteers."""

from casebook import (
    CircleSpec,
    Member,
    Steps,
    cents,
    circle,
    day,
    expect,
    expense,
    group,
    instant,
    member,
    named_split,
    scenario,
    transfer,
)

ana, bo, cy, dev, eli = (
    member(name, id=i)
    for i, name in zip((1, 3, 5, 7, 9), ("Ana", "Bo", "Cy", "Dev", "Eli"), strict=True)
)
early = member("Flo", id=4)
late = member("Flo", id=11)
gus, hal, ivy = (member(name, id=i) for i, name in enumerate(("Gus", "Hal", "Ivy"), 12))
cards = {gus: cents(5001), hal: cents(11001), ivy: cents(12002)}
order = expense("shirts")


def club(flo: Member) -> CircleSpec:
    return circle("Shirt club", members=(ana, bo, cy, dev, eli, flo, gus, hal, ivy))


def buy(flo: Member) -> Steps:
    """The club divides the full price, including tax, by shirt count."""
    yield (
        order.charge(
            cents(28004),
            on=day("2026-12-12"),
            paid_by=cards,
            split={ana: 1, bo: 2, cy: 3, dev: 4, eli: 8, flo: 10},
        )
        .recorded_by(hal, at=instant("2026-12-12 12:00Z"))
        .focus_on(ana)
    )
    yield expect(order.has_contributions(cards))


@scenario(id="shirts.flo_first", start=club(early))
def case_flo_first() -> Steps:
    """Flo wins the tied cent. Ana pays Gus for her single shirt."""
    yield from buy(early)
    yield expect(
        order.has_shares(
            {
                ana: cents(1000),
                bo: cents(2000),
                cy: cents(3000),
                dev: cents(4001),
                eli: cents(8001),
                early: cents(10002),
            }
        ),
        group.suggests(
            transfer(ana, gus, cents(1000)),
            transfer(bo, ivy, cents(2000)),
            transfer(early, ivy, cents(10002)),
            transfer(cy, hal, cents(3000)),
            transfer(dev, gus, cents(4001)),
            transfer(eli, hal, cents(8001)),
        ),
    )


@scenario(id="shirts.cy_first", start=club(late))
def case_cy_first() -> Steps:
    """Cy wins the tied cent. Ana pays Hal and the five other buyers switch recipients too."""
    yield from buy(late)
    yield expect(
        order.has_shares(
            {
                ana: cents(1000),
                bo: cents(2000),
                cy: cents(3001),
                dev: cents(4001),
                eli: cents(8001),
                late: cents(10001),
            }
        ),
        group.suggests(
            transfer(ana, hal, cents(1000)),
            transfer(bo, gus, cents(2000)),
            transfer(cy, gus, cents(3001)),
            transfer(dev, ivy, cents(4001)),
            transfer(eli, ivy, cents(8001)),
            transfer(late, hal, cents(10001)),
        ),
    )


@scenario(id="shirts.six", start=circle("Small order", members=(ana, bo, cy)))
def case_six() -> Steps:
    """On six shirts with a $10 setup fee all three fractions tie at two thirds."""
    setup = expense("setup")
    yield (
        cy.pays_for(setup.id, cents(1_000), on=day("2026-12-12"), split={ana: 4, bo: 1, cy: 1})
        .recorded_by(cy, at=instant("2026-12-12 12:00Z"))
        .focus_on(ana)
    )
    yield expect(
        setup.has_shares({ana: cents(667), bo: cents(167), cy: cents(166)}),
        group.suggests(transfer(ana, cy, cents(667)), transfer(bo, cy, cents(167))),
    )


# The same two forced plans with fixed IDs, exact arithmetic and no tied remainders.
hosting = expense("hosting")
files = named_split("photos")
uploads = files.definition("year")
club_day = day("2026-12-12")
noon = instant("2026-12-12 12:00Z")
archive = circle("Photo club", members=(ana, bo, cy, dev, eli, late, gus, hal, ivy))
first_counts = {ana: 2000, bo: 4000, cy: 6001, dev: 8000, eli: 16000, late: 20000}
agreed = uploads.starts_on(club_day, weights=first_counts).recorded_by(hal, at=noon)
hosted = hosting.charge(cents(28004), on=club_day, paid_by=cards, split=files).recorded_by(
    hal, at=noon
)
move = uploads.correct_to(first_counts | {cy: 6000, late: 20001}).recorded_by(
    cy, at=instant("2026-12-12 12:03Z")
)
fixed = {ana: cents(1000), bo: cents(2000), dev: cents(4001), eli: cents(8001)}
common = expect(
    group.has_payment_count(0),
    hosting.uses_definition(uploads),
    hosting.has_contributions(cards),
)


def reassign_one() -> Steps:
    """One of the 56,001 photos belongs to Flo instead of Cy."""
    yield agreed
    yield hosted
    yield common
    yield expect(
        hosting.has_shares(fixed | {cy: cents(3001), late: cents(10001)}),
        group.suggests(
            transfer(ana, hal, cents(1000)),
            transfer(bo, gus, cents(2000)),
            transfer(cy, gus, cents(3001)),
            transfer(dev, ivy, cents(4001)),
            transfer(eli, ivy, cents(8001)),
            transfer(late, hal, cents(10001)),
        ),
    )
    yield move.focus_on(dev)
    yield common
    yield expect(
        group.has_history(agreed, hosted, move),
        hosting.has_shares(fixed | {cy: cents(3000), late: cents(10002)}),
        group.suggests(
            transfer(ana, gus, cents(1000)),
            transfer(bo, ivy, cents(2000)),
            transfer(cy, hal, cents(3000)),
            transfer(dev, gus, cents(4001)),
            transfer(eli, hal, cents(8001)),
            transfer(late, ivy, cents(10002)),
        ),
    )


def reimburse(dev_pays: Member, eli_pays: Member) -> Steps:
    """The six buyers pay their exact revised amounts before seeing each other's transfers."""
    yield from reassign_one()
    for buyer, card, value in (
        (ana, gus, 1000),
        (bo, ivy, 2000),
        (cy, hal, 3000),
        (dev, dev_pays, 4001),
        (eli, eli_pays, 8001),
        (late, ivy, 10002),
    ):
        yield buyer.pays(card, cents(value), on=club_day, id=buyer.name).recorded_by(
            buyer, at=instant("2026-12-12 12:15Z")
        )
        yield expect(
            buyer.is_settled(), group.has_payment_total(cents(value), sender=buyer, recipient=card)
        )
    yield expect(group.has_payment_count(6), group.has_payment_total(cents(28004)))


@scenario(id="photos.saved", start=archive)
def case_dev_and_eli_keep_ivy() -> Steps:
    """Only Dev and Eli keep their old instructions. Ivy receives twice what she paid."""
    yield from reimburse(ivy, ivy)
    yield expect(
        group.has_payment_count(4, recipient=ivy),
        group.has_payment_total(cents(24004), recipient=ivy),
        ivy.owes(cents(12002)),
        group.suggests(transfer(ivy, gus, cents(4001)), transfer(ivy, hal, cents(8001))),
    )
    yield ivy.pays(gus, cents(4001), on=club_day, id="gus").recorded_by(
        ivy, at=instant("2026-12-12 13:00Z")
    )
    yield ivy.pays(hal, cents(8001), on=club_day, id="hal").recorded_by(
        ivy, at=instant("2026-12-12 13:01Z")
    )
    yield expect(
        group.has_payment_count(8),
        group.has_payment_total(cents(40006)),
        group.has_payment_count(2, sender=ivy),
        group.has_payment_total(cents(12002), sender=ivy),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="photos.rechecked", start=archive)
def case_dev_and_eli_refresh() -> Steps:
    """Dev and Eli check the recipients again. Six transfers settle the whole club."""
    yield from reimburse(gus, hal)
    yield expect(
        group.has_payment_total(cents(12002), recipient=ivy),
        group.has_payment_count(0, sender=ivy),
        group.everyone_is_settled(),
        group.suggests(),
    )
