"""The same $50 debt can take one transfer or four on a shortest list."""

from casebook import (
    Member,
    Money,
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

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev = member("Cy", id=3), member("Dev", id=4)
eli, flo = member("Eli", id=5), member("Flo", id=6)
gus, hal = member("Gus", id=7), member("Hal", id=8)
diners = (ana, bo, cy, dev, eli, flo, gus, hal)
friends = circle("Friends", members=diners)
friday = day("2026-10-02")
dinner = expense("dinner")
cards = {eli: dollars(110), flo: dollars(110), gus: dollars(110), hal: dollars(70)}
others = (
    transfer(ana, eli, dollars(10)),
    transfer(ana, flo, dollars(10)),
    transfer(ana, gus, dollars(10)),
    transfer(ana, hal, dollars(20)),
    transfer(bo, eli, dollars(50)),
    transfer(cy, flo, dollars(50)),
)


def first_payment(amount: Money) -> Steps:
    """Four people cover dinner. Dev pays Gus before anyone else pays."""
    yield dinner.charge(
        dollars(400), on=friday, paid_by=cards, split=equal_shares(*diners)
    ).recorded_by(eli, at=instant("2026-10-02 20:00Z"))
    yield expect(
        dinner.has_contributions(cards),
        dinner.has_shares(dict.fromkeys(diners, dollars(50))),
        group.has_balances(
            {
                ana: dollars(-50),
                bo: dollars(-50),
                cy: dollars(-50),
                dev: dollars(-50),
                eli: dollars(60),
                flo: dollars(60),
                gus: dollars(60),
                hal: dollars(20),
            }
        ),
        group.suggests(*others, transfer(dev, gus, dollars(50))),
    )
    yield (
        dev.pays(gus, amount, id="first", on=friday)
        .recorded_by(dev, at=instant("2026-10-02 20:10Z"))
        .focus_on(ana)
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(amount, sender=dev, recipient=gus),
        ana.owes(dollars(50)),
    )


def follow(*remaining: Transfer) -> Steps:
    """Check the full list after each suggested payment."""
    for index, row in enumerate(remaining):
        yield expect(group.suggests(*remaining[index:]))
        yield row.sender.pays(row.recipient, row.amount, on=friday, id=f"rest-{index}").recorded_by(
            row.sender, at=instant(f"2026-10-02 20:1{index + 1}Z")
        )
    yield expect(group.everyone_is_settled(), group.suggests())


def finish(*remaining: Transfer) -> Steps:
    yield from follow(*remaining)
    yield expect(
        group.has_payment_count(7),
        group.has_payment_total(dollars(200)),
        *(group.has_payment_total(dollars(50), sender=m) for m in (ana, bo, cy, dev)),
    )


@scenario(id="dinner.full", start=friends)
def case_full() -> Steps:
    """Dev sends the suggested $50. Ana makes four of the seven payments."""
    yield from first_payment(dollars(50))
    yield expect(dev.is_settled(), gus.can_collect(dollars(10)))
    yield from finish(*others)
    yield expect(
        group.has_payment_count(4, sender=ana),
        group.has_payment_count(1, sender=bo),
        group.has_payment_count(1, sender=cy),
        group.has_payment_count(1, sender=dev),
    )


@scenario(id="dinner.part", start=friends)
def case_part() -> Steps:
    """Dev starts with $20. Nobody needs more than two transfers."""
    yield from first_payment(dollars(20))
    yield expect(dev.owes(dollars(30)), gus.can_collect(dollars(40)))
    yield from finish(
        transfer(ana, eli, dollars(10)),
        transfer(ana, gus, dollars(40)),
        transfer(bo, eli, dollars(50)),
        transfer(cy, flo, dollars(30)),
        transfer(cy, hal, dollars(20)),
        transfer(dev, flo, dollars(30)),
    )
    yield expect(
        group.has_payment_count(2, sender=ana),
        group.has_payment_count(1, sender=bo),
        group.has_payment_count(2, sender=cy),
        group.has_payment_count(2, sender=dev),
    )


six = (ana, bo, cy, dev, eli, flo)
lunch = circle("Lunch", members=six)
bill = expense("lunch")
four_cards = {cy: dollars(120), dev: dollars(60), eli: dollars(60), flo: dollars(60)}


def small_cards(second: Member) -> Steps:
    """Bo pays Flo by agreement. Either Ana or Bo then pays Eli."""
    yield bill.charge(
        dollars(300), on=friday, paid_by=four_cards, split=equal_shares(*six)
    ).recorded_by(cy, at=instant("2026-10-02 13:00Z"))
    yield expect(
        bill.has_contributions(four_cards),
        bill.has_shares(dict.fromkeys(six, dollars(50))),
        group.suggests(
            transfer(ana, cy, dollars(20)),
            transfer(ana, dev, dollars(10)),
            transfer(ana, eli, dollars(10)),
            transfer(ana, flo, dollars(10)),
            transfer(bo, cy, dollars(50)),
        ),
    )
    yield (
        bo.pays(flo, dollars(10), id="flo", on=friday)
        .recorded_by(bo, at=instant("2026-10-02 13:10Z"))
        .with_note("The friends move Flo’s $10 from Ana’s list to Bo’s.")
    )
    yield expect(
        ana.owes(dollars(50)),
        bo.owes(dollars(40)),
        cy.can_collect(dollars(70)),
        dev.can_collect(dollars(10)),
        eli.can_collect(dollars(10)),
        flo.is_settled(),
        group.has_payment_count(1),
        group.has_payment_total(dollars(10), sender=bo, recipient=flo),
        group.suggests(
            transfer(ana, cy, dollars(30)),
            transfer(ana, dev, dollars(10)),
            transfer(ana, eli, dollars(10)),
            transfer(bo, cy, dollars(40)),
        ),
    )
    yield (
        second.pays(eli, dollars(10), id="eli", on=friday)
        .recorded_by(second, at=instant("2026-10-02 13:15Z"))
        .focus_on(ana)
    )
    yield expect(
        eli.is_settled(), group.has_payment_total(dollars(10), sender=second, recipient=eli)
    )


def finish_lunch(ana_amount: Money, bo_amount: Money) -> Steps:
    yield from follow(
        transfer(ana, cy, ana_amount),
        transfer(ana, dev, dollars(10)),
        transfer(bo, cy, bo_amount),
    )
    yield expect(
        group.has_payment_count(5),
        group.has_payment_total(dollars(100)),
        group.has_payment_total(dollars(50), sender=ana),
        group.has_payment_total(dollars(50), sender=bo),
    )


@scenario(id="lunch.ana_pays_eli", start=lunch)
def case_ana_pays_eli() -> Steps:
    """Ana follows the list. After Bo pays Flo, Ana sends three payments and Bo one."""
    yield from small_cards(ana)
    yield from finish_lunch(dollars(30), dollars(40))
    yield expect(
        group.has_payment_count(3, sender=ana),
        group.has_payment_count(2, sender=bo),
        group.has_payment_count(3, sender=ana, after=payment("flo")),
        group.has_payment_count(1, sender=bo, after=payment("flo")),
    )


@scenario(id="lunch.bo_pays_eli", start=lunch)
def case_bo_pays_eli() -> Steps:
    """Bo pays Eli instead. After Bo pays Flo, each sends two payments."""
    yield from small_cards(bo)
    yield from finish_lunch(dollars(40), dollars(30))
    yield expect(
        group.has_payment_count(2, sender=ana),
        group.has_payment_count(3, sender=bo),
        group.has_payment_count(2, sender=ana, after=payment("flo")),
        group.has_payment_count(2, sender=bo, after=payment("flo")),
    )
