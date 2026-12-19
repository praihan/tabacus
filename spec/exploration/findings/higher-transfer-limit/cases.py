"""For each live suggestion, send the most the bank allows, then check again."""

from casebook import (
    Fixture,
    Member,
    Money,
    Steps,
    Transfer,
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

ana, bo, cy, dev = (member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy", "Dev"), 1))
saturday = day("2026-12-12")
passes = expense("passes")
cards = {cy: dollars(150), dev: dollars(150)}
festival = Fixture(
    id="festival.passes",
    title="Ana buys one $75 pass and Bo buys three. Cy and Dev cover $150 each.",
    start=circle("Festival", members=(ana, bo, cy, dev)),
    steps=(
        passes.charge(dollars(300), on=saturday, paid_by=cards, split={ana: 1, bo: 3}).recorded_by(
            cy, at=instant("2026-12-12 10:00Z")
        ),
    ),
)
ana_to_cy = transfer(ana, cy, dollars(75))
bo_to_cy = transfer(bo, cy, dollars(75))
bo_to_dev = transfer(bo, dev, dollars(150))
opening = expect(
    passes.has_shares({ana: dollars(75), bo: dollars(225)}),
    passes.has_contributions(cards),
    group.suggests(ana_to_cy, bo_to_cy, bo_to_dev),
)
ana_pays = ana.pays(cy, dollars(75), on=saturday, id="ana").recorded_by(
    ana, at=instant("2026-12-12 10:30Z")
)


def bo_starts_dev(amount: Money) -> Steps:
    """Bo sends as much of Dev's $150 as the bank permits in one go."""
    yield (
        bo.pays(dev, amount, on=saturday, id="first-dev")
        .recorded_by(bo, at=instant("2026-12-12 11:00Z"))
        .focus_on(ana)
    )
    yield expect(group.has_payment_total(amount, sender=bo, recipient=dev))


def finished(ana_count: int) -> Steps:
    """Check the workload and gross amounts at settlement."""
    yield expect(
        group.has_payment_count(ana_count, sender=ana),
        group.has_payment_count(3, sender=bo),
        group.has_payment_count(ana_count + 3),
        group.has_payment_total(dollars(75), sender=ana),
        group.has_payment_total(dollars(225), sender=bo),
        group.has_payment_total(dollars(150), recipient=cy),
        group.has_payment_total(dollars(150), recipient=dev),
        group.has_payment_total(dollars(300)),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="festival.hundred", start=festival)
def case_hundred() -> Steps:
    """With a $100 limit, Bo's first transfer leaves Ana paying both friends."""
    yield opening
    yield from bo_starts_dev(dollars(100))
    rest = transfer(bo, cy, dollars(125))
    yield expect(
        ana.owes(dollars(75)),
        group.suggests(transfer(ana, cy, dollars(25)), transfer(ana, dev, dollars(50)), rest),
    )
    yield ana.pays(cy, dollars(25), on=saturday, id="ana-cy").recorded_by(
        ana, at=instant("2026-12-12 12:00Z")
    )
    yield expect(group.suggests(transfer(ana, dev, dollars(50)), rest))
    yield ana.pays(dev, dollars(50), on=saturday, id="ana-dev").recorded_by(
        ana, at=instant("2026-12-12 12:05Z")
    )
    yield expect(group.suggests(rest))
    yield bo.pays(cy, dollars(100), on=saturday, id="bo-cy").recorded_by(
        bo, at=instant("2026-12-12 13:00Z")
    )
    yield expect(group.suggests(transfer(bo, cy, dollars(25))))
    yield bo.pays(cy, dollars(25), on=saturday, id="balance").recorded_by(
        bo, at=instant("2026-12-12 13:05Z")
    )
    yield from finished(2)


@scenario(id="festival.seventy_five", start=festival)
def case_seventy_five() -> Steps:
    """With a $75 limit, Ana can pay Dev in one go."""
    yield opening
    yield from bo_starts_dev(dollars(75))
    rest = transfer(bo, cy, dollars(150))
    yield expect(ana.owes(dollars(75)), group.suggests(transfer(ana, dev, dollars(75)), rest))
    yield ana.pays(dev, dollars(75), on=saturday, id="ana-dev").recorded_by(
        ana, at=instant("2026-12-12 12:00Z")
    )
    yield expect(group.suggests(rest))
    yield bo.pays(cy, dollars(75), on=saturday, id="bo-cy").recorded_by(
        bo, at=instant("2026-12-12 13:00Z")
    )
    yield expect(group.suggests(bo_to_cy))
    yield bo.pays(cy, dollars(75), on=saturday, id="balance").recorded_by(
        bo, at=instant("2026-12-12 13:05Z")
    )
    yield from finished(1)


@scenario(id="festival.ana_first", start=festival)
def case_ana_first() -> Steps:
    """With the $100 limit, Ana paying first keeps the total at four transfers."""
    yield opening
    yield ana_pays
    yield expect(ana.is_settled(), group.suggests(bo_to_cy, bo_to_dev))
    yield from bo_starts_dev(dollars(100))
    rest = transfer(bo, dev, dollars(50))
    yield expect(group.suggests(bo_to_cy, rest))
    yield bo.pays(cy, dollars(75), on=saturday, id="bo-cy").recorded_by(
        bo, at=instant("2026-12-12 13:00Z")
    )
    yield expect(group.suggests(rest))
    yield bo.pays(dev, dollars(50), on=saturday, id="balance").recorded_by(
        bo, at=instant("2026-12-12 13:05Z")
    )
    yield from finished(1)


# Three families buy 5, 8 and 16 tickets at $25 each. Four volunteers cover the order.
eli, flo, gus = member("Eli", id=5), member("Flo", id=6), member("Gus", id=7)
ticket_cards = {dev: dollars(150), eli: dollars(100), flo: dollars(150), gus: dollars(325)}
tickets = expense("tickets")
ticket_order = Fixture(
    id="tickets.sale",
    title="The three families owe $125, $200 and $400 for the tickets.",
    start=circle("Show", members=(ana, bo, cy, dev, eli, flo, gus)),
    steps=(
        tickets.charge(
            dollars(725), on=saturday, paid_by=ticket_cards, split={ana: 5, bo: 8, cy: 16}
        ).recorded_by(gus, at=instant("2026-12-12 10:00Z")),
    ),
)
bo_gus = transfer(bo, gus, dollars(200))
cy_dev = transfer(cy, dev, dollars(150))
cy_eli = transfer(cy, eli, dollars(100))
cy_flo = transfer(cy, flo, dollars(150))
bo_dev = transfer(bo, dev, dollars(100))
bo_eli = transfer(bo, eli, dollars(100))
cy_gus = transfer(cy, gus, dollars(250))
batch = instant("2026-12-12 11:00Z")


def ticket_checks() -> Steps:
    """Check the invoice and the original five suggested payments."""
    yield expect(
        tickets.has_contributions(ticket_cards),
        tickets.has_shares({ana: dollars(125), bo: dollars(200), cy: dollars(400)}),
        group.suggests(transfer(ana, gus, dollars(125)), bo_gus, cy_dev, cy_eli, cy_flo),
    )


def ticket_start() -> Steps:
    """After Ana's first $75 to Gus the next list sends all three families elsewhere."""
    yield from ticket_checks()
    yield ana.pays(gus, dollars(75), on=saturday, id="first").recorded_by(ana, at=batch)
    yield expect(
        ana.owes(dollars(50)),
        bo.owes(dollars(200)),
        group.suggests(transfer(ana, dev, dollars(50)), bo_dev, bo_eli, cy_flo, cy_gus),
    )


def installments(
    sender: Member,
    recipient: Member,
    steps: tuple[tuple[int, int], ...],
    *rest: Transfer,
    in_cents: bool = False,
) -> Steps:
    """Each pair gives the current suggestion and amount sent in the selected unit."""
    unit = cents if in_cents else dollars
    for n, (suggested, sent) in enumerate(steps, 1):
        yield expect(group.suggests(transfer(sender, recipient, unit(suggested)), *rest))
        ref = f"{sender.name}-{recipient.name}-{n}"
        yield sender.pays(recipient, unit(sent), on=saturday, id=ref).recorded_by(sender, at=batch)


def show_settled(bo_count: int, total_count: int) -> Steps:
    """Each cardholder receives the same amount on every route."""
    yield expect(
        group.has_payment_count(total_count),
        group.has_payment_count(2, sender=ana),
        group.has_payment_count(bo_count, sender=bo),
        group.has_payment_count(6, sender=cy),
        group.has_payment_total(dollars(725)),
        group.has_payment_total(dollars(125), sender=ana),
        group.has_payment_total(dollars(200), sender=bo),
        group.has_payment_total(dollars(400), sender=cy),
        *(group.has_payment_total(amt, recipient=m) for m, amt in ticket_cards.items()),
        group.everyone_is_settled(),
        group.suggests(),
    )


hundred = ((100, 75), (25, 25))
one_fifty = ((150, 75), (75, 75))


def original_finish() -> Steps:
    """Bo pays Gus and Cy covers the other three cards."""
    yield from installments(bo, gus, ((200, 75), (125, 75), (50, 50)), cy_dev, cy_eli, cy_flo)
    yield from installments(cy, dev, one_fifty, cy_eli, cy_flo)
    yield from installments(cy, eli, hundred, cy_flo)
    yield from installments(cy, flo, one_fifty)
    yield from show_settled(3, 11)


@scenario(id="tickets.refresh", start=ticket_order)
def case_live_tickets() -> Steps:
    """Ana follows the new suggestion to Dev. Bo needs four payments at the $75 limit."""
    yield from ticket_start()
    yield (
        ana.pays(dev, dollars(50), on=saturday, id="second").recorded_by(ana, at=batch).focus_on(bo)
    )
    yield from installments(bo, dev, hundred, bo_eli, cy_flo, cy_gus)
    yield from installments(bo, eli, hundred, cy_flo, cy_gus)
    yield from installments(cy, flo, one_fifty, cy_gus)
    yield from installments(cy, gus, ((250, 75), (175, 75), (100, 75), (25, 25)))
    yield from show_settled(4, 12)


@scenario(id="tickets.keep_gus", start=ticket_order)
def case_original_tickets() -> Steps:
    """Ana finishes paying Gus. Bo needs three payments at the same $75 limit."""
    yield from ticket_start()
    yield (
        ana.pays(gus, dollars(50), on=saturday, id="second").recorded_by(ana, at=batch).focus_on(bo)
    )
    yield from original_finish()


@scenario(id="tickets.under_limit", start=ticket_order)
def case_under_limit() -> Steps:
    """Sending one cent under the limit first keeps every payment on the refreshed lists."""
    yield from ticket_checks()
    yield (
        ana.pays(gus, cents(7499), on=saturday, id="first").recorded_by(ana, at=batch).focus_on(bo)
    )
    yield expect(
        ana.owes(cents(5001)),
        bo.owes(dollars(200)),
        group.suggests(transfer(ana, gus, cents(5001)), bo_gus, cy_dev, cy_eli, cy_flo),
    )
    yield ana.pays(gus, cents(5001), on=saturday, id="second").recorded_by(ana, at=batch)
    yield from original_finish()


# At the fair, changing the limit a penny in either direction saves a transfer.
fair_cards = {dev: dollars(140), eli: dollars(60), flo: dollars(160), gus: dollars(90)}
vouchers = expense("vouchers")
fair = Fixture(
    id="fair.purchase",
    title="Three families buy 45 vouchers at $10 each.",
    start=circle("School fair", members=(ana, bo, cy, dev, eli, flo, gus)),
    steps=(
        vouchers.charge(
            dollars(450), on=saturday, paid_by=fair_cards, split={ana: 17, bo: 20, cy: 8}
        ).recorded_by(gus, at=instant("2026-12-12 10:00Z")),
    ),
)
fair_rest = (
    transfer(ana, gus, dollars(90)),
    transfer(bo, dev, dollars(140)),
    transfer(bo, eli, dollars(60)),
    transfer(cy, flo, dollars(80)),
)


def fair_start(amount: int) -> Steps:
    """The only variable is the limit in cents, which Ana sends to Flo."""
    yield expect(
        vouchers.has_contributions(fair_cards),
        vouchers.has_shares({ana: dollars(170), bo: dollars(200), cy: dollars(80)}),
        group.suggests(transfer(ana, flo, dollars(80)), *fair_rest),
    )
    yield (
        ana.pays(flo, cents(amount), on=saturday, id="first")
        .recorded_by(ana, at=batch)
        .focus_on(ana)
    )


def fair_finish(count: int, ana_count: int) -> Steps:
    """Check all payments in both directions at settlement."""
    yield expect(
        group.has_payment_count(count),
        group.has_payment_total(dollars(450)),
        group.has_payment_count(ana_count, sender=ana),
        group.has_payment_count(5, sender=bo),
        group.has_payment_count(2, sender=cy),
        group.has_payment_total(dollars(170), sender=ana),
        group.has_payment_total(dollars(200), sender=bo),
        group.has_payment_total(dollars(80), sender=cy),
        *(group.has_payment_total(amt, recipient=m) for m, amt in fair_cards.items()),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="fair.fifty", start=fair)
def case_fifty() -> Steps:
    """At a $50 limit the first $50 to Flo changes all five pairs."""
    yield from fair_start(5000)
    other = (
        transfer(ana, eli, dollars(60)),
        transfer(bo, flo, dollars(110)),
        transfer(bo, gus, dollars(90)),
        transfer(cy, dev, dollars(80)),
    )
    sixty = ((60, 50), (10, 10))
    yield from installments(ana, dev, sixty, *other)
    yield from installments(ana, eli, sixty, *other[1:])
    yield from installments(bo, flo, ((110, 50), *sixty), *other[2:])
    yield from installments(bo, gus, ((90, 50), (40, 40)), *other[3:])
    yield from installments(cy, dev, ((80, 50), (30, 30)))
    yield from fair_finish(12, 5)


def nearby(limit: int, rem80: int, rem90: int, rem140: int, last140: int, rem60: int) -> Steps:
    """Check the opening pairs and each remaining suggestion, all in cents."""
    yield from fair_start(limit)
    yield from installments(ana, flo, ((rem80, rem80),), *fair_rest, in_cents=True)
    yield from installments(
        ana, gus, ((9000, limit), (rem90, rem90)), *fair_rest[1:], in_cents=True
    )
    yield from installments(
        bo,
        dev,
        ((14000, limit), (rem140, limit), (last140, last140)),
        *fair_rest[2:],
        in_cents=True,
    )
    yield from installments(bo, eli, ((6000, limit), (rem60, rem60)), *fair_rest[3:], in_cents=True)
    yield from installments(cy, flo, ((8000, limit), (rem80, rem80)), in_cents=True)
    yield from fair_finish(11, 4)


@scenario(id="fair.below", start=fair)
def case_below() -> Steps:
    """At $49.99 the original pairs remain on the list through all eleven transfers."""
    yield from nearby(4999, 3001, 4001, 9001, 4002, 1001)


@scenario(id="fair.above", start=fair)
def case_above() -> Steps:
    """At $50.01 the original pairs also last through eleven transfers."""
    yield from nearby(5001, 2999, 3999, 8999, 3998, 999)


hal = member("Hal", id=8)
rentals = expense("rentals")
rental_cards = {eli: dollars(50), flo: dollars(50), gus: dollars(125), hal: dollars(150)}
rental_shares = {ana: dollars(25), bo: dollars(75), cy: dollars(125), dev: dollars(150)}
ski_trip = Fixture(
    id="ski.rentals",
    title="Four cards cover 15 ski rentals at $25 each. Each transfer is limited to $100.",
    start=circle("Ski trip", members=(ana, bo, cy, dev, eli, flo, gus, hal)),
    steps=(
        rentals.charge(
            dollars(375), on=saturday, paid_by=rental_cards, split={ana: 1, bo: 3, cy: 5, dev: 6}
        ).recorded_by(hal, at=instant("2026-12-12 10:00Z")),
    ),
)
ana_eli = transfer(ana, eli, dollars(25))
bo_eli_ski = transfer(bo, eli, dollars(25))
bo_flo = transfer(bo, flo, dollars(50))
dev_hal = transfer(dev, hal, dollars(150))


def first_installment(recipient: Member) -> Steps:
    """Keep Cy's first $75 fixed. Change only the cardholder who receives it."""
    yield expect(
        rentals.has_contributions(rental_cards),
        rentals.has_shares(rental_shares),
        group.suggests(ana_eli, bo_eli_ski, bo_flo, transfer(cy, gus, dollars(125)), dev_hal),
    )
    yield (
        cy.pays(recipient, dollars(75), on=saturday, id="first")
        .recorded_by(cy, at=batch)
        .focus_on(cy)
    )
    yield expect(
        cy.owes(dollars(50)),
        group.has_payment_count(1),
        group.has_payment_total(dollars(75), sender=cy, recipient=recipient),
    )


def ski_settled(bo_count: int) -> Steps:
    """Check how often each family pays and how much changes hands."""
    yield expect(
        group.has_payment_count(5 + bo_count),
        group.has_payment_count(1, sender=ana),
        group.has_payment_count(bo_count, sender=bo),
        group.has_payment_count(2, sender=cy),
        group.has_payment_count(2, sender=dev),
        group.has_payment_total(dollars(375)),
        *(group.has_payment_total(amt, sender=m) for m, amt in rental_shares.items()),
        *(group.has_payment_total(amt, recipient=m) for m, amt in rental_cards.items()),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="ski.gus", start=ski_trip)
def case_gus() -> Steps:
    """Cy starts with $75 to Gus. Bo pays twice and the group needs seven transfers."""
    yield from first_installment(gus)
    rest = transfer(cy, gus, dollars(50))
    yield from installments(ana, eli, ((25, 25),), bo_eli_ski, bo_flo, rest, dev_hal)
    yield from installments(bo, eli, ((25, 25),), bo_flo, rest, dev_hal)
    yield from installments(bo, flo, ((50, 50),), rest, dev_hal)
    yield from installments(cy, gus, ((50, 50),), dev_hal)
    yield from installments(dev, hal, ((150, 100), (50, 50)))
    yield from ski_settled(2)


@scenario(id="ski.hal", start=ski_trip)
def case_hal() -> Steps:
    """Cy starts with $75 to Hal. Bo pays once and six transfers suffice."""
    yield from first_installment(hal)
    to_hal = transfer(bo, hal, dollars(75))
    to_flo = transfer(cy, flo, dollars(50))
    to_eli = transfer(dev, eli, dollars(25))
    to_gus = transfer(dev, gus, dollars(125))
    yield expect(group.suggests(ana_eli, to_hal, to_flo, to_eli, to_gus))
    yield bo.pays(hal, dollars(75), on=saturday, id="bo").recorded_by(bo, at=batch)
    yield expect(group.suggests(ana_eli, to_flo, to_eli, to_gus))
    yield cy.pays(flo, dollars(50), on=saturday, id="cy").recorded_by(cy, at=batch)
    yield expect(group.suggests(ana_eli, to_eli, to_gus))
    yield dev.pays(gus, dollars(100), on=saturday, id="dev").recorded_by(dev, at=batch)
    yield from installments(ana, gus, ((25, 25),), transfer(dev, eli, dollars(50)))
    yield from installments(dev, eli, ((50, 50),))
    yield from ski_settled(1)
