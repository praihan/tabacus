"""Record actual transfers and inspect suggestions under an external $1 minimum."""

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

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev = member("Cy", id=3), member("Dev", id=4)
saturday = day("2026-12-12")
kits = expense("tool-kits")
first = payment("bo-to-dev")
cards = {cy: cents(3_999), dev: cents(4_001)}
order = Fixture(
    id="kits.purchase",
    title="Cy and Dev cover an $80 order for Ana and Bo.",
    start=circle("Workshop", members=(ana, bo, cy, dev)),
    steps=(
        kits.charge(
            dollars(80), on=saturday, paid_by=cards, split=equal_shares(ana, bo)
        ).recorded_by(cy, at=instant("2026-12-12 12:00Z")),
    ),
)
opening = expect(
    kits.has_shares({ana: dollars(40), bo: dollars(40)}),
    kits.has_contributions(cards),
    group.suggests(
        transfer(ana, cy, cents(3_999)),
        transfer(ana, dev, cents(1)),
        transfer(bo, dev, dollars(40)),
    ),
)


def bo_pays_dev(amount: Money) -> Steps:
    """Change only the size of Bo's first transfer."""
    yield opening
    yield (
        bo.pays(dev, amount, on=saturday, id=first.id)
        .recorded_by(bo, at=instant("2026-12-12 13:00Z"))
        .focus_on(dev)
    )
    yield expect(
        first.has_amount(amount),
        group.has_payment_count(1),
        group.has_payment_total(amount, sender=bo, recipient=dev),
        ana.owes(dollars(40)),
        cy.can_collect(cents(3_999)),
    )


@scenario(id="kits.full", start=order)
def case_full() -> Steps:
    """Bo follows the $40 suggestion. Dev still needs a penny."""
    yield from bo_pays_dev(dollars(40))
    yield expect(
        bo.is_settled(),
        dev.can_collect(cents(1)),
        group.suggests(transfer(ana, cy, cents(3_999)), transfer(ana, dev, cents(1))),
    )
    yield ana.pays(cy, cents(3_999), on=saturday, id="ana-to-cy").recorded_by(
        ana, at=instant("2026-12-12 13:05Z")
    )
    yield expect(
        cy.is_settled(),
        bo.is_settled(),
        ana.owes(cents(1)),
        dev.can_collect(cents(1)),
        group.suggests(transfer(ana, dev, cents(1))),
        group.has_payment_count(2),
        group.has_payment_total(cents(7_999)),
    )


def finish(*remaining: Transfer) -> Steps:
    """Follow the remaining instructions, checking the full list after each payment."""
    for index, row in enumerate(remaining):
        yield expect(group.suggests(*remaining[index:]))
        yield row.sender.pays(
            row.recipient, row.amount, on=saturday, id=f"rest-{index}"
        ).recorded_by(row.sender, at=instant(f"2026-12-12 13:0{index + 1}Z"))
    yield expect(group.everyone_is_settled(), group.suggests())


@scenario(id="kits.half", start=order)
def case_half() -> Steps:
    """Bo sends $20 first. The remaining three suggestions are all at least $19.99."""
    yield from bo_pays_dev(dollars(20))
    yield expect(bo.owes(dollars(20)), dev.can_collect(cents(2_001)))
    yield from finish(
        transfer(ana, cy, cents(1_999)),
        transfer(ana, dev, cents(2_001)),
        transfer(bo, cy, dollars(20)),
    )
    yield expect(
        group.has_payment_count(4),
        group.has_payment_total(dollars(80)),
        group.has_payment_count(2, sender=ana),
        group.has_payment_count(2, sender=bo),
        group.has_payment_total(dollars(40), sender=ana),
        group.has_payment_total(dollars(40), sender=bo),
        group.has_payment_total(cents(3_999), recipient=cy),
        group.has_payment_total(cents(4_001), recipient=dev),
    )


ada, bea, cal = member("Ada", id=1), member("Bea", id=2), member("Cal", id=3)
gus, hal, ivy = member("Gus", id=4), member("Hal", id=5), member("Ivy", id=6)
snacks = expense("snacks")
counter = {gus: dollars(2), hal: dollars(2), ivy: cents(450)}
cafe = Fixture(
    id="cafe.purchase",
    title="Gus, Hal and Ivy cover $8.50 in snacks for three friends.",
    start=circle("Cafe", members=(ada, bea, cal, gus, hal, ivy)),
    steps=(
        snacks.charge(
            cents(850), on=saturday, paid_by=counter, split={ada: 3, bea: 5, cal: 9}
        ).recorded_by(ivy, at=instant("2026-12-12 12:00Z")),
    ),
)
other_payments = (
    transfer(ada, gus, cents(150)),
    transfer(bea, gus, cents(50)),
    transfer(bea, hal, dollars(2)),
)
snack_plan = expect(
    snacks.has_shares({ada: cents(150), bea: cents(250), cal: cents(450)}),
    snacks.has_contributions(counter),
    group.suggests(*other_payments, transfer(cal, ivy, cents(450))),
)


@scenario(id="cafe.exact_match", start=cafe)
def case_exact_match() -> Steps:
    """Paying Ivy in full leaves Ada with no way to send her $1.50 under the minimum."""
    yield snack_plan
    yield (
        cal.pays(ivy, cents(450), on=saturday, id="exact")
        .recorded_by(cal, at=instant("2026-12-12 12:30Z"))
        .focus_on(ada)
    )
    yield expect(
        cal.is_settled(),
        ivy.is_settled(),
        ada.owes(cents(150)),
        bea.owes(cents(250)),
        gus.can_collect(dollars(2)),
        hal.can_collect(dollars(2)),
        group.suggests(*other_payments),
        group.has_payment_count(1),
        group.has_payment_total(cents(450)),
    )


@scenario(id="cafe.wait", start=cafe)
def case_wait() -> Steps:
    """Cal waits. Ada and Bea send Ivy $1.50 each before following the refreshed plan."""
    yield snack_plan
    yield ada.pays(ivy, cents(150), on=saturday, id="ada").recorded_by(
        ada, at=instant("2026-12-12 12:40Z")
    )
    yield expect(
        group.suggests(
            transfer(bea, gus, cents(50)),
            transfer(bea, hal, dollars(2)),
            transfer(cal, gus, cents(150)),
            transfer(cal, ivy, dollars(3)),
        )
    )
    yield (
        bea.pays(ivy, cents(150), on=saturday, id="bea")
        .recorded_by(bea, at=instant("2026-12-12 12:50Z"))
        .focus_on(cal)
    )
    yield from finish(
        transfer(bea, gus, dollars(1)),
        transfer(cal, gus, dollars(1)),
        transfer(cal, hal, dollars(2)),
        transfer(cal, ivy, cents(150)),
    )
    yield expect(
        group.has_payment_count(6),
        group.has_payment_total(cents(850)),
        group.has_payment_count(3, sender=cal),
        group.has_payment_total(cents(450), sender=cal),
        group.has_payment_total(cents(450), recipient=ivy),
    )


eli = member("Eli", id=5)
recording = expense("microphones")
studio_cards = {cy: dollars(25), dev: dollars(25), eli: cents(5_002)}
studio = Fixture(
    id="band.equipment",
    title="Ana and Bo buy $50.01 microphones. Cy, Dev and Eli put the order on three cards.",
    start=circle("Band", members=(ana, bo, cy, dev, eli)),
    steps=(
        recording.charge(
            cents(10_002), on=saturday, paid_by=studio_cards, split=equal_shares(ana, bo)
        ).recorded_by(eli, at=instant("2026-12-12 12:00Z")),
    ),
)


def pay_cy(buyer: Member) -> Steps:
    """Vary only which musician sends Cy the full $25."""
    yield expect(
        recording.has_contributions(studio_cards),
        recording.has_shares({ana: cents(5_001), bo: cents(5_001)}),
        group.suggests(
            transfer(ana, cy, dollars(25)),
            transfer(ana, dev, dollars(25)),
            transfer(ana, eli, cents(1)),
            transfer(bo, eli, cents(5_001)),
        ),
    )
    yield (
        buyer.pays(cy, dollars(25), on=saturday, id="first")
        .recorded_by(cy, at=instant("2026-12-12 13:00Z"))
        .focus_on(ana)
    )
    yield expect(cy.is_settled(), group.has_payment_total(dollars(25), sender=buyer, recipient=cy))


@scenario(id="band.ana", start=studio)
def case_ana_starts() -> Steps:
    """Ana pays Cy as suggested. The penny remains on the list."""
    yield from pay_cy(ana)
    yield expect(
        ana.owes(cents(2_501)),
        bo.owes(cents(5_001)),
        group.suggests(
            transfer(ana, dev, dollars(25)),
            transfer(ana, eli, cents(1)),
            transfer(bo, eli, cents(5_001)),
        ),
    )


@scenario(id="band.bo", start=studio)
def case_bo_starts() -> Steps:
    """Bo pays Cy. All four actual payments are at least $25."""
    yield from pay_cy(bo)
    yield expect(ana.owes(cents(5_001)), bo.owes(cents(2_501)))
    yield from finish(
        transfer(ana, dev, dollars(25)),
        transfer(ana, eli, cents(2_501)),
        transfer(bo, eli, cents(2_501)),
    )
    yield expect(
        group.has_payment_count(4),
        group.has_payment_total(cents(10_002)),
        group.has_payment_count(2, sender=ana),
        group.has_payment_count(2, sender=bo),
        group.has_payment_total(cents(5_001), sender=ana),
        group.has_payment_total(cents(5_001), sender=bo),
        group.has_payment_total(cents(5_002), recipient=eli),
    )


# All the pairs must change on an $8.25 order.
dee, jay = member("Dee", id=7), member("Jay", id=8)
popcorn = expense("popcorn")
volunteers = {gus: cents(125), hal: cents(125), ivy: cents(275), jay: dollars(3)}
students = {ada: dollars(1), bea: cents(150), cal: cents(275), dee: dollars(3)}
stand = Fixture(
    id="cafe.popcorn",
    title="Four students buy popcorn at 25 cents a scoop. Four volunteers cover the cost.",
    start=circle("Stand", members=(ada, bea, cal, dee, gus, hal, ivy, jay)),
    steps=(
        popcorn.charge(
            cents(825), on=saturday, paid_by=volunteers, split={ada: 4, bea: 6, cal: 11, dee: 12}
        ).recorded_by(gus, at=instant("2026-12-12 12:00Z")),
    ),
)
small_cards = (
    transfer(ada, gus, dollars(1)),
    transfer(bea, gus, cents(25)),
    transfer(bea, hal, cents(125)),
)
opening_popcorn = expect(
    popcorn.has_shares(students),
    popcorn.has_contributions(volunteers),
    group.suggests(*small_cards, transfer(cal, ivy, cents(275)), transfer(dee, jay, dollars(3))),
)


@scenario(id="stand.listed", start=stand)
def case_listed_pair() -> Steps:
    """Cal sends just $1 of the $2.75 to Ivy. Every balance still meets the minimum."""
    yield opening_popcorn
    yield (
        cal.pays(ivy, dollars(1), on=saturday, id="first")
        .recorded_by(cal, at=instant("2026-12-12 12:30Z"))
        .focus_on(cal)
    )
    yield expect(
        cal.owes(cents(175)),
        ivy.can_collect(cents(175)),
        group.suggests(
            *small_cards, transfer(cal, ivy, cents(175)), transfer(dee, jay, dollars(3))
        ),
        group.has_payment_count(1),
        group.has_payment_total(dollars(1)),
    )


@scenario(id="stand.new_pairs", start=stand)
def case_new_pairs() -> Steps:
    """Ada and Bea choose different recipients. Six payments settle the order at the $1 minimum."""
    yield opening_popcorn
    yield (
        ada.pays(ivy, dollars(1), on=saturday, id="first")
        .recorded_by(ada, at=instant("2026-12-12 12:30Z"))
        .focus_on(cal)
    )
    yield expect(
        ada.is_settled(),
        ivy.can_collect(cents(175)),
        group.suggests(
            transfer(bea, gus, cents(25)),
            transfer(bea, hal, cents(125)),
            transfer(cal, gus, dollars(1)),
            transfer(cal, ivy, cents(175)),
            transfer(dee, jay, dollars(3)),
        ),
    )
    yield bea.pays(jay, cents(150), on=saturday, id="second").recorded_by(
        bea, at=instant("2026-12-12 12:35Z")
    )
    yield from finish(
        transfer(cal, gus, cents(125)),
        transfer(cal, jay, cents(150)),
        transfer(dee, hal, cents(125)),
        transfer(dee, ivy, cents(175)),
    )
    yield expect(
        group.has_payment_count(6),
        group.has_payment_total(cents(825)),
        *(group.has_payment_total(v, sender=m) for m, v in students.items()),
        *(group.has_payment_total(v, recipient=m) for m, v in volunteers.items()),
    )


@scenario(id="kits.forward", start=order)
def case_both_pay_dev() -> Steps:
    """If Dev can pass money on, three $1-or-larger payments work. They move $119.99."""
    yield opening
    yield bo.pays(dev, dollars(40), on=saturday, id=first.id).recorded_by(
        bo, at=instant("2026-12-12 13:00Z")
    )
    yield expect(
        dev.can_collect(cents(1)),
        group.suggests(transfer(ana, cy, cents(3999)), transfer(ana, dev, cents(1))),
    )
    yield (
        ana.pays(dev, dollars(40), on=saturday, id="ana-to-dev")
        .recorded_by(ana, at=instant("2026-12-12 13:01Z"))
        .focus_on(dev)
    )
    yield expect(
        group.has_payment_total(dollars(80), recipient=dev),
        ana.is_settled(),
        bo.is_settled(),
        dev.owes(cents(3999)),
    )
    yield from finish(transfer(dev, cy, cents(3999)))
    yield expect(
        group.has_payment_count(3),
        group.has_payment_total(cents(11999)),
        group.has_payment_total(cents(3999), sender=dev),
    )


# Four teams order 61 tote bags at $10 each.
shop = circle("Supplies", members=(ana, bo, cy, dev, eli, ivy, dee, jay))
totes = expense("totes")
by_card = {eli: dollars(125), ivy: dollars(255), dee: cents(4499), jay: cents(18501)}
by_team = {ana: dollars(160), bo: dollars(140), cy: dollars(180), dev: dollars(130)}
tiny = transfer(ana, eli, cents(1))
listed = transfer(cy, eli, cents(12499))
bo_ivy = transfer(bo, ivy, dollars(140))
ana_dee = transfer(ana, dee, cents(4499))
dev_jay = transfer(dev, jay, dollars(130))
ana_ivy = transfer(ana, ivy, dollars(115))
cy_jay = transfer(cy, jay, cents(5501))


def tote_order(amount: Money) -> Steps:
    yield totes.charge(
        dollars(610), on=saturday, paid_by=by_card, split={ana: 16, bo: 14, cy: 18, dev: 13}
    ).recorded_by(ivy, at=instant("2026-12-12 12:15Z"))
    yield expect(
        totes.has_contributions(by_card),
        totes.has_shares(by_team),
        group.suggests(tiny, ana_ivy, ana_dee, bo_ivy, listed, cy_jay, dev_jay),
    )
    yield (
        cy.pays(eli, amount, on=saturday, id="cy")
        .recorded_by(cy, at=instant("2026-12-12 13:00Z"))
        .focus_on(ana)
    )


def same_workload() -> Steps:
    yield expect(
        group.has_payment_count(7),
        group.has_payment_total(dollars(610)),
        group.everyone_is_settled(),
        group.suggests(),
        *(group.has_payment_total(a, sender=buyer) for buyer, a in by_team.items()),
        *(group.has_payment_total(a, recipient=person) for person, a in by_card.items()),
        *(
            group.has_payment_count(n, sender=buyer)
            for buyer, n in ((ana, 3), (bo, 1), (cy, 2), (dev, 1))
        ),
        *(
            group.has_payment_count(n, recipient=person)
            for person, n in ((eli, 2), (ivy, 2), (dee, 1), (jay, 2))
        ),
    )


@scenario(id="totes.listed", start=shop)
def case_totes_listed() -> Steps:
    """Cy sends Eli $124.99. Ana needs another way to send the last penny."""
    yield from tote_order(cents(12499))
    yield expect(eli.can_collect(cents(1)))
    rest = (ana_ivy, ana_dee, bo_ivy, cy_jay, dev_jay)
    for i, row in enumerate(rest):
        yield expect(group.suggests(tiny, *rest[i:]))
        yield row.sender.pays(row.recipient, row.amount, on=saturday, id=f"tote-{i}").recorded_by(
            row.sender, at=instant(f"2026-12-12 13:0{i + 1}Z")
        )
    yield expect(
        group.has_payment_count(6),
        group.has_payment_total(cents(60999)),
        ana.owes(cents(1)),
        eli.can_collect(cents(1)),
        group.suggests(tiny),
    )
    yield (
        ana.pays(eli, cents(1), on=saturday, id="coin")
        .recorded_by(ana, at=instant("2026-12-12 13:15Z"))
        .with_note("The service has a dollar minimum. Ana hands Eli a penny in person.")
    )
    yield from same_workload()


@scenario(id="totes.sixty_five", start=shop)
def case_totes_sixty_five() -> Steps:
    """Cy sends Eli $65 first. The smallest payment is $44.99 and nobody makes an extra transfer."""
    yield from tote_order(dollars(65))
    yield expect(eli.can_collect(dollars(60)))
    yield from finish(
        transfer(ana, eli, dollars(60)),
        ana_dee,
        transfer(ana, jay, cents(5501)),
        bo_ivy,
        transfer(cy, ivy, dollars(115)),
        dev_jay,
    )
    yield from same_workload()
