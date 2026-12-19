"""Compare the group's remaining payments after Ana sends $9.99 or rounds up by a cent."""

from casebook import (
    ActionStep,
    Fixture,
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
tickets = expense("tickets")
first = payment("ana-to-cy")
purchase = Fixture(
    id="tickets.purchase",
    title="Cy and Dev cover two $109.99 tickets for Ana and Bo.",
    start=circle("Concert", members=(ana, bo, cy, dev)),
    steps=(
        tickets.charge(
            cents(21_998),
            on=saturday,
            paid_by={cy: cents(11_998), dev: dollars(100)},
            split=equal_shares(ana, bo),
        ).recorded_by(cy, at=instant("2026-12-12 12:00Z")),
    ),
)
opening = expect(
    tickets.has_shares({ana: cents(10_999), bo: cents(10_999)}),
    tickets.has_contributions({cy: cents(11_998), dev: dollars(100)}),
    group.suggests(
        transfer(ana, cy, cents(999)),
        transfer(ana, dev, dollars(100)),
        transfer(bo, cy, cents(10_999)),
    ),
)


def pay_cy(amount: Money) -> ActionStep:
    """Ana applies the whole transfer to her ticket."""
    sent = ana.pays(cy, amount, on=saturday, id=first.id)
    return (
        sent.recorded_by(ana, at=instant("2026-12-12 13:00Z"))
        .focus_on(ana)
        .expect(
            first.has_amount(amount), group.has_payment_count(1), group.has_payment_total(amount)
        )
    )


def finish(*plan: Transfer) -> Steps:
    """Follow the remaining suggestions in order and check for changes after each payment."""
    for index, row in enumerate(plan):
        yield expect(group.suggests(*plan[index:]))
        yield row.sender.pays(
            row.recipient, row.amount, on=saturday, id=f"rest-{index}"
        ).recorded_by(row.sender, at=instant(f"2026-12-12 14:0{index}Z"))
    yield expect(group.everyone_is_settled(), group.suggests())


concert_totals = expect(
    group.has_payment_total(cents(21_998)),
    group.has_payment_total(cents(10_999), sender=ana),
    group.has_payment_total(cents(10_999), sender=bo),
)


@scenario(id="tickets.round_up", start=purchase)
def case_round_up() -> Steps:
    """Ana sends $10 and the remaining $99.99 goes to Cy too."""
    yield opening
    yield pay_cy(dollars(10))
    yield expect(
        ana.owes(cents(9_999)),
        bo.owes(cents(10_999)),
        cy.can_collect(cents(10_998)),
        dev.can_collect(dollars(100)),
    )
    yield from finish(
        transfer(ana, cy, cents(9_999)),
        transfer(bo, cy, cents(999)),
        transfer(bo, dev, dollars(100)),
    )
    yield concert_totals
    yield expect(
        group.has_payment_count(4),
        group.has_payment_count(2, sender=ana, recipient=cy),
        group.has_payment_total(cents(10_999), sender=ana, recipient=cy),
        group.has_payment_count(2, sender=bo),
    )


@scenario(id="tickets.exact", start=purchase)
def case_exact() -> Steps:
    """Ana sends the suggested $9.99 and the remaining $100 goes to Dev."""
    yield opening
    yield pay_cy(cents(999))
    yield expect(
        ana.owes(dollars(100)),
        bo.owes(cents(10_999)),
        cy.can_collect(cents(10_999)),
        dev.can_collect(dollars(100)),
    )
    yield from finish(transfer(ana, dev, dollars(100)), transfer(bo, cy, cents(10_999)))
    yield concert_totals
    yield expect(
        group.has_payment_count(3),
        group.has_payment_count(1, sender=ana, recipient=cy),
        group.has_payment_total(cents(999), sender=ana, recipient=cy),
        group.has_payment_count(1, sender=bo),
    )


cam, eli = member("Cam", id=5), member("Eli", id=6)
flo, gil, hal = member("Flo", id=7), member("Gil", id=8), member("Hal", id=9)
price = cents(999)
show = Fixture(
    id="show.purchase",
    title="Ana and Bo buy two tickets each and Cam buys three. Each ticket costs $9.99.",
    start=circle("Show", members=(ana, bo, cam, eli, flo, gil, hal)),
    steps=(
        tickets.charge(
            cents(6_993),
            on=saturday,
            paid_by={eli: cents(3_996), flo: price, gil: price, hal: price},
            split={ana: 2, bo: 2, cam: 3},
        ).recorded_by(eli, at=instant("2026-12-12 12:00Z")),
    ),
)


def pay_eli(amount: Money) -> Steps:
    """Check Cam's original destination, then show Cam the effect of Ana's payment."""
    yield expect(
        group.suggests(
            transfer(ana, eli, price),
            transfer(ana, flo, price),
            transfer(bo, gil, price),
            transfer(bo, hal, price),
            transfer(cam, eli, cents(2_997)),
        )
    )
    yield (
        ana.pays(eli, amount, on=saturday, id="ana-to-eli")
        .recorded_by(ana, at=instant("2026-12-12 13:00Z"))
        .focus_on(cam)
        .expect(group.has_payment_total(amount), cam.owes(cents(2_997)))
    )


show_totals = expect(
    group.has_payment_total(cents(6_993)),
    group.has_payment_total(cents(2_997), sender=cam),
)


@scenario(id="show.round_up", start=show)
def case_show_round_up() -> Steps:
    """Ana pays $10. Cam now pays three people, all different from Eli."""
    yield from pay_eli(dollars(10))
    yield from finish(
        transfer(ana, eli, cents(998)),
        transfer(bo, eli, cents(1_998)),
        transfer(cam, flo, price),
        transfer(cam, gil, price),
        transfer(cam, hal, price),
    )
    yield show_totals
    yield expect(
        group.has_payment_count(6),
        group.has_payment_count(3, sender=cam),
        group.has_payment_count(1, sender=bo),
    )


@scenario(id="show.exact", start=show)
def case_show_exact() -> Steps:
    """Ana pays $9.99. Cam sends Eli the full $29.97 in one payment."""
    yield from pay_eli(price)
    yield from finish(
        transfer(ana, flo, price),
        transfer(bo, gil, price),
        transfer(bo, hal, price),
        transfer(cam, eli, cents(2_997)),
    )
    yield show_totals
    yield expect(
        group.has_payment_count(5),
        group.has_payment_count(1, sender=cam),
        group.has_payment_count(2, sender=bo),
    )
