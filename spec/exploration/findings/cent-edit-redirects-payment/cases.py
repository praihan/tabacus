"""Compare using a single payment list with acting on different versions."""

from casebook import (
    Member,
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
    scenario,
    transfer,
)

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev = member("Cy", id=3), member("Dev", id=4)
friends = circle("Friends", members=(ana, bo, cy, dev))
booking = expense("cabin")
saturday = day("2026-10-10")


def _through_correction() -> Steps:
    """Dev's correction swaps the two suggested recipients."""
    yield booking.charge(
        dollars(400),
        on=saturday,
        paid_by={cy: dollars(200), dev: dollars(200)},
        split=equal_shares(ana, bo, cy, dev),
    ).recorded_by(cy, at=instant("2026-10-10 18:00Z"))
    yield expect(group.suggests(transfer(ana, cy, dollars(100)), transfer(bo, dev, dollars(100))))

    yield booking.correct_charge(
        cents(40_001), paid_by={cy: dollars(200), dev: cents(20_001)}
    ).recorded_by(dev, at=instant("2026-10-10 18:01Z"))
    yield expect(group.suggests(transfer(ana, dev, cents(10_001)), transfer(bo, cy, dollars(100))))


def _through_anas_payment() -> Steps:
    """Ana follows the first plan and records her payment after Dev's correction."""
    yield from _through_correction()
    # The ledger records only the day of payment and the instant of entry.
    yield ana.pays(cy, dollars(100), on=saturday, id="ana-paid").recorded_by(
        ana, at=instant("2026-10-10 18:05Z")
    )
    yield expect(group.suggests(transfer(ana, dev, cents(1)), transfer(bo, dev, dollars(100))))


@scenario(id="settlement.cabin.mixed_suggestions", start=friends)
def case_mixed_suggestions() -> Steps:
    """Ana and Bo follow different versions of the plan, leaving Cy to forward $100."""
    # In this story both transfers happen outside Tabacus before either is recorded.
    yield from _through_anas_payment()
    yield (
        bo.pays(cy, dollars(100), on=saturday, id="bo-paid")
        .recorded_by(bo, at=instant("2026-10-10 18:06Z"))
        .focus_on(cy, note="Both senders paid Cy. Cy now has $100 of Dev’s reimbursement.")
    )
    yield expect(
        group.has_balances({ana: cents(-1), bo: cents(0), cy: dollars(-100), dev: cents(10_001)}),
        group.suggests(transfer(ana, dev, cents(1)), transfer(cy, dev, dollars(100))),
    )


@scenario(id="settlement.cabin.original_suggestions", start=friends)
def case_original_suggestions() -> Steps:
    """Ana and Bo both follow the original plan, leaving only a cent to settle."""
    yield from _through_anas_payment()
    # Bo would also pay Dev if he checked again after Ana's entry.
    yield (
        bo.pays(dev, dollars(100), on=saturday, id="bo-paid")
        .recorded_by(bo, at=instant("2026-10-10 18:06Z"))
        .focus_on(cy, note="Keeping the original recipients leaves only the extra cent unpaid.")
    )
    yield expect(group.suggests(transfer(ana, dev, cents(1))), cy.is_settled(), ana.owes(cents(1)))


def _through_bos_payment() -> Steps:
    """Bo records his payment first. Ana's current suggestion is entirely to Dev."""
    yield from _through_correction()
    yield bo.pays(cy, dollars(100), on=saturday, id="bo-paid").recorded_by(
        bo, at=instant("2026-10-10 18:05Z")
    )
    yield expect(group.suggests(transfer(ana, dev, cents(10_001))))


@scenario(id="settlement.cabin.ana_uses_original_after_bo", start=friends)
def case_ana_uses_original_after_bo() -> Steps:
    """Recording Bo first still leaves Cy forwarding $100 if Ana uses her original plan."""
    yield from _through_bos_payment()
    yield ana.pays(cy, dollars(100), on=saturday, id="ana-paid").recorded_by(
        ana, at=instant("2026-10-10 18:06Z")
    )
    yield expect(group.suggests(transfer(ana, dev, cents(1)), transfer(cy, dev, dollars(100))))


@scenario(id="settlement.cabin.ana_rechecks_after_bo", start=friends)
def case_ana_rechecks_after_bo() -> Steps:
    """After Bo records his payment, Ana follows the current suggestion and everyone settles."""
    yield from _through_bos_payment()
    yield ana.pays(dev, cents(10_001), on=saturday, id="ana-paid").recorded_by(
        ana, at=instant("2026-10-10 18:06Z")
    )
    yield expect(group.everyone_is_settled())


# Three fixed orders and two corrections to just one set of card slips.
eli, flo = member("Eli", id=5), member("Flo", id=6)
club = circle("Club", members=(ana, bo, cy, dev, eli, flo))
order = expense("ana-order")
first_card = {dev: cents(4999), eli: dollars(25), flo: dollars(25)}
next_card = {dev: dollars(50), eli: cents(2499), flo: dollars(25)}
final_card = {dev: cents(5001), eli: cents(2499), flo: cents(2499)}
orders = expect(
    ana.owes(cents(9999)), bo.owes(dollars(100)), cy.owes(cents(10001)), group.has_payment_count(0)
)


def card_slips() -> Steps:
    """The three lists give Ana, then Bo, then Cy a full payment to Dev."""
    yield order.charge(cents(9999), on=saturday, paid_by=first_card, split={ana: 1}).recorded_by(
        dev, at=instant("2026-10-10 10:00Z")
    )
    yield (
        expense("bo-order")
        .charge(
            dollars(100), on=saturday, paid_by={dev: dollars(50), eli: dollars(50)}, split={bo: 1}
        )
        .recorded_by(eli, at=instant("2026-10-10 10:01Z"))
    )
    yield (
        expense("cy-order")
        .charge(
            cents(10001), on=saturday, paid_by={eli: dollars(25), flo: cents(7501)}, split={cy: 1}
        )
        .recorded_by(flo, at=instant("2026-10-10 10:02Z"))
    )
    yield orders
    yield expect(
        order.has_contributions(first_card),
        group.suggests(
            transfer(ana, dev, cents(9999)),
            transfer(bo, eli, dollars(100)),
            transfer(cy, flo, cents(10001)),
        ),
    )
    yield order.correct_charge(cents(9999), paid_by=next_card).recorded_by(
        eli, at=instant("2026-10-10 10:05Z")
    )
    yield orders
    yield expect(
        order.has_contributions(next_card),
        group.suggests(
            transfer(ana, eli, cents(9999)),
            transfer(bo, dev, dollars(100)),
            transfer(cy, flo, cents(10001)),
        ),
    )
    yield order.correct_charge(cents(9999), paid_by=final_card).recorded_by(
        flo, at=instant("2026-10-10 10:10Z")
    )
    yield orders
    yield expect(
        order.has_contributions(final_card),
        group.suggests(
            transfer(ana, eli, cents(9999)),
            transfer(bo, flo, dollars(100)),
            transfer(cy, dev, cents(10001)),
        ),
    )


def three_buyers(first: Member, second: Member) -> Steps:
    """The three buyers make their transfers before any of them records a payment."""
    yield ana.pays(first, cents(9999), on=saturday, id="ana").recorded_by(
        ana, at=instant("2026-10-10 10:20Z")
    )
    yield bo.pays(second, dollars(100), on=saturday, id="bo").recorded_by(
        bo, at=instant("2026-10-10 10:21Z")
    )
    yield (
        cy.pays(dev, cents(10001), on=saturday, id="cy")
        .recorded_by(cy, at=instant("2026-10-10 10:22Z"))
        .focus_on(dev)
    )
    yield expect(
        ana.is_settled(),
        bo.is_settled(),
        cy.is_settled(),
        group.has_payment_count(3),
        group.has_payment_total(dollars(300)),
    )


@scenario(id="club.three_lists", start=club)
def case_three_lists() -> Steps:
    """Each buyer saw a different list. All three send their full amount to Dev."""
    yield from card_slips()
    yield from three_buyers(dev, dev)
    yield expect(
        group.has_payment_total(dollars(300), recipient=dev),
        dev.owes(cents(19999)),
        eli.can_collect(cents(9999)),
        flo.can_collect(dollars(100)),
        group.suggests(transfer(dev, eli, cents(9999)), transfer(dev, flo, dollars(100))),
    )
    yield dev.pays(eli, cents(9999), on=saturday, id="to-eli").recorded_by(
        dev, at=instant("2026-10-10 10:23Z")
    )
    yield expect(group.suggests(transfer(dev, flo, dollars(100))))
    yield dev.pays(flo, dollars(100), on=saturday, id="to-flo").recorded_by(
        dev, at=instant("2026-10-10 10:24Z")
    )
    yield expect(
        group.has_payment_total(cents(19999), sender=dev),
        group.has_payment_count(5),
        group.has_payment_total(cents(49999)),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="club.final_list", start=club)
def case_final_list() -> Steps:
    """All three use the last list. Dev receives just $100.01 and nobody forwards money."""
    yield from card_slips()
    yield from three_buyers(eli, flo)
    yield expect(
        group.has_payment_total(cents(10001), recipient=dev),
        group.has_payment_total(cents(9999), recipient=eli),
        group.has_payment_total(dollars(100), recipient=flo),
        group.everyone_is_settled(),
        group.suggests(),
    )


# Only Flo relies on the screenshot. Everyone records each transfer at once.
gus, hal, ivy = member("Gus", id=7), member("Hal", id=8), member("Ivy", id=9)
buyers = (ana, bo, cy, dev, eli, flo)
market = circle("Craft market", members=(*buyers, gus, hal, ivy))
prints = expense("prints")
quantities = dict(zip(buyers, (40, 80, 70, 90, 51, 119), strict=True))
screenshot = transfer(flo, ivy, dollars(119))
current = (
    transfer(ana, hal, dollars(40)),
    transfer(bo, ivy, dollars(80)),
    transfer(cy, gus, dollars(70)),
    transfer(dev, ivy, dollars(90)),
    transfer(eli, gus, dollars(51)),
    transfer(flo, hal, dollars(119)),
)


def change_cards() -> Steps:
    """Gus covered a dollar initially attributed to Hal. Prints cost $1 each."""
    cards = {gus: dollars(120), hal: dollars(160), ivy: dollars(170)}
    fixed = {gus: dollars(121), hal: dollars(159), ivy: dollars(170)}
    shares = {buyer: dollars(n) for buyer, n in quantities.items()}
    yield prints.charge(dollars(450), on=saturday, paid_by=cards, split=quantities).recorded_by(
        gus, at=instant("2026-10-10 12:00Z")
    )
    yield expect(
        prints.has_shares(shares),
        prints.has_contributions(cards),
        group.suggests(
            transfer(ana, gus, dollars(40)),
            transfer(bo, gus, dollars(80)),
            transfer(cy, hal, dollars(70)),
            transfer(dev, hal, dollars(90)),
            transfer(eli, ivy, dollars(51)),
            screenshot,
        ),
    )
    yield prints.correct_charge(dollars(450), paid_by=fixed).recorded_by(
        hal, at=instant("2026-10-10 12:05Z")
    )
    yield expect(
        prints.has_shares(shares),
        prints.has_contributions(fixed),
        group.suggests(*current),
        group.has_payment_count(0),
    )


def follow_list(rows: tuple[Transfer, ...], *unpaid: Transfer) -> Steps:
    for i, row in enumerate(rows):
        minute = 10 + i
        yield expect(group.suggests(*rows[i:], *unpaid))
        yield row.sender.pays(
            row.recipient, row.amount, on=saturday, id=f"pay-{minute}"
        ).recorded_by(row.sender, at=instant(f"2026-10-10 12:{minute:02d}Z"))


def flo_uses_screenshot(minute: int) -> Steps:
    yield (
        flo.pays(ivy, dollars(119), on=saturday, id="flo")
        .recorded_by(flo, at=instant(f"2026-10-10 12:{minute:02d}Z"))
        .focus_on(
            ivy, note="Flo pays the $119 on her screenshot. Ivy’s card covered $170 throughout."
        )
    )


def all_paid() -> Steps:
    yield expect(
        group.everyone_is_settled(),
        group.suggests(),
        group.has_payment_count(7),
        *(group.has_payment_total(dollars(n), sender=buyer) for buyer, n in quantities.items()),
    )


@scenario(id="prints.flo_last", start=market)
def case_flo_last() -> Steps:
    """Five buyers check as they pay. Flo pays last and Ivy must forward $119."""
    yield from change_cards()
    yield from follow_list(current[:-1], current[-1])
    yield expect(ivy.is_settled(), group.suggests(current[-1]))
    yield from flo_uses_screenshot(15)
    yield expect(
        group.has_payment_count(6),
        group.has_payment_total(dollars(450)),
        group.has_payment_total(dollars(289), recipient=ivy),
        *(buyer.is_settled() for buyer in buyers),
        ivy.owes(dollars(119)),
        hal.can_collect(dollars(119)),
        group.suggests(transfer(ivy, hal, dollars(119))),
    )
    yield ivy.pays(hal, dollars(119), on=saturday, id="forward").recorded_by(
        ivy, at=instant("2026-10-10 12:16Z")
    )
    yield from all_paid()
    yield expect(
        group.has_payment_total(dollars(569)), group.has_payment_total(dollars(119), sender=ivy)
    )


@scenario(id="prints.flo_first", start=market)
def case_flo_first() -> Steps:
    """Flo pays first. Ana splits her $40 and Ivy keeps exactly $170."""
    yield from change_cards()
    yield from flo_uses_screenshot(9)
    yield expect(ivy.can_collect(dollars(51)), flo.is_settled())
    yield from follow_list(
        (
            transfer(ana, gus, dollars(31)),
            transfer(ana, hal, dollars(9)),
            transfer(bo, hal, dollars(80)),
            transfer(cy, hal, dollars(70)),
            transfer(dev, gus, dollars(90)),
            transfer(eli, ivy, dollars(51)),
        )
    )
    yield from all_paid()
    yield expect(
        group.has_payment_total(dollars(450)),
        group.has_payment_count(2, sender=ana),
        group.has_payment_total(dollars(170), recipient=ivy),
        group.has_payment_count(0, sender=ivy),
    )
