"""Observed ticket reimbursements when one full suggestion settles neither party."""

from casebook import (
    ActionStep,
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

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev, eli = member("Cy", id=3), member("Dev", id=4), member("Eli", id=5)
club = circle("Concert tickets", members=(ana, bo, cy, dev, eli))
saturday = day("2026-12-12")


def tickets() -> ActionStep:
    action = (
        expense("tickets")
        .charge(
            dollars(100),
            on=saturday,
            paid_by={cy: dollars(20), dev: dollars(50), eli: dollars(30)},
            split={ana: 3, bo: 2},
        )
        .recorded_by(cy, at=instant("2026-12-12 12:00Z"))
    )
    return action.expect(
        group.suggests(
            transfer(ana, cy, dollars(10)),
            transfer(ana, dev, dollars(50)),
            transfer(bo, cy, dollars(10)),
            transfer(bo, eli, dollars(30)),
        )
    )


@scenario(id="tickets.full_payment_settles_neither_member", start=club)
def case_full_middle_payment() -> Steps:
    """Ana pays Cy the suggested $10. Both keep their other instructions."""
    yield tickets()
    yield (
        ana.pays(cy, dollars(10), on=saturday, id="ana-cy")
        .recorded_by(ana, at=instant("2026-12-12 18:00Z"))
        .focus_on(ana)
    )
    yield expect(
        ana.owes(dollars(50)),
        cy.can_collect(dollars(10)),
        group.suggests(
            transfer(ana, dev, dollars(50)),
            transfer(bo, cy, dollars(10)),
            transfer(bo, eli, dollars(30)),
        ),
    )


@scenario(id="tickets.pay_dev_in_full", start=club)
def case_pay_dev_in_full() -> Steps:
    """Paying Dev the full $50 leaves Bo's two instructions intact."""
    yield tickets()
    yield (
        ana.pays(dev, dollars(50), on=saturday, id="ana-dev")
        .recorded_by(ana, at=instant("2026-12-12 18:00Z"))
        .focus_on(ana)
    )
    yield expect(
        dev.is_settled(),
        group.suggests(
            transfer(ana, cy, dollars(10)),
            transfer(bo, cy, dollars(10)),
            transfer(bo, eli, dollars(30)),
        ),
    )


@scenario(id="tickets.pay_dev_half", start=club)
def case_pay_dev_half() -> Steps:
    """Paying Dev $25 changes Bo's instructions to $15 for Cy and $25 for Dev."""
    yield tickets()
    yield ana.pays(dev, dollars(25), on=saturday, id="ana-dev").recorded_by(
        ana, at=instant("2026-12-12 18:00Z")
    )
    yield expect(
        group.suggests(
            transfer(ana, cy, dollars(5)),
            transfer(ana, eli, dollars(30)),
            transfer(bo, cy, dollars(15)),
            transfer(bo, dev, dollars(25)),
        )
    )


# Same bill throughout. Every transfer goes toward a current suggestion.
evening = instant("2026-12-12 20:00Z")
ten, twenty, thirty = dollars(10), dollars(20), dollars(30)
to_cy = transfer(ana, cy, ten)


def partial(value: Money) -> Steps:
    """Ana follows her first instruction. Bo sends part of his $20 to Eli."""
    cards = {cy: twenty, dev: twenty, eli: twenty}
    seats = expense("seats")
    yield seats.charge(dollars(60), on=saturday, paid_by=cards, split={ana: 1, bo: 1}).recorded_by(
        dev, at=evening
    )
    remaining = (transfer(ana, dev, twenty), transfer(bo, cy, ten), transfer(bo, eli, twenty))
    yield expect(
        seats.has_contributions(cards),
        seats.has_shares({ana: thirty, bo: thirty}),
        group.suggests(to_cy, *remaining),
    )
    yield ana.pays(cy, ten, on=saturday, id="first").recorded_by(ana, at=evening)
    yield expect(ana.owes(twenty), cy.can_collect(ten), group.suggests(*remaining))
    yield bo.pays(eli, value, on=saturday, id="part").recorded_by(bo, at=evening).focus_on(ana)
    yield expect(
        ana.owes(twenty),
        cy.can_collect(ten),
        group.has_payment_count(2),
        group.has_payment_total(ten, sender=ana, recipient=cy),
        group.has_payment_total(value, sender=bo, recipient=eli),
    )


def close_out(plan: tuple[Transfer, ...], total: int, amount: Money) -> Steps:
    """Pay the rest in list order and verify how often the same people paid each other."""
    for number, t in enumerate(plan):
        yield expect(group.suggests(*plan[number:]))
        yield t.sender.pays(t.recipient, t.amount, on=saturday, id=f"close-{number}").recorded_by(
            t.sender, at=evening
        )
    yield expect(
        group.has_payment_count(total),
        group.has_payment_total(amount),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="seats.ten", start=club)
def case_again() -> Steps:
    """Bo's $10 to Eli puts Ana's $10 to Cy back on the list."""
    yield from partial(ten)
    yield from close_out(
        (to_cy, transfer(ana, eli, ten), transfer(bo, dev, twenty)), 5, dollars(60)
    )
    yield expect(
        group.has_payment_count(2, sender=ana, recipient=cy),
        group.has_payment_total(twenty, sender=ana, recipient=cy),
    )


@scenario(id="seats.penny_short", start=club)
def case_no_repeat() -> Steps:
    """Bo sends Eli $9.99. Ana pays Dev, and Bo sends Cy the last $10."""
    yield from partial(cents(999))
    yield from close_out(
        (transfer(ana, dev, twenty), transfer(bo, cy, ten), transfer(bo, eli, cents(1001))),
        5,
        dollars(60),
    )
    yield expect(
        group.has_payment_count(1, sender=ana, recipient=cy),
        group.has_payment_total(ten, sender=ana, recipient=cy),
    )


flo, gus = member("Flo", id=6), member("Gus", id=7)
show = circle("Matinee", members=(ana, bo, cy, dev, eli, flo, gus))


@scenario(id="seats.three_times", start=show)
def case_three_times() -> Steps:
    """Ana gets the same $10 instruction three times. Cy makes two partial payments."""
    tickets = expense("matinee")
    cards = {m: thirty for m in (dev, eli, flo, gus)}
    yield tickets.charge(
        dollars(120), on=saturday, paid_by=cards, split={ana: 5, bo: 2, cy: 5}
    ).recorded_by(flo, at=evening)
    yield expect(
        tickets.has_contributions(cards),
        tickets.has_shares({ana: dollars(50), bo: twenty, cy: dollars(50)}),
    )
    repeated = transfer(ana, dev, ten)
    first = (
        transfer(ana, eli, ten),
        transfer(ana, flo, thirty),
        transfer(bo, dev, twenty),
        transfer(cy, eli, twenty),
        transfer(cy, gus, thirty),
    )
    yield expect(group.suggests(repeated, *first))
    yield ana.pays(dev, ten, on=saturday, id="one").recorded_by(ana, at=evening)
    yield expect(group.suggests(*first))
    yield cy.pays(eli, ten, on=saturday, id="part-eli").recorded_by(cy, at=evening)
    second = (
        transfer(ana, flo, thirty),
        transfer(bo, eli, twenty),
        transfer(cy, dev, ten),
        transfer(cy, gus, thirty),
    )
    yield expect(group.suggests(repeated, *second))
    yield ana.pays(dev, ten, on=saturday, id="two").recorded_by(ana, at=evening)
    yield expect(group.suggests(*second))
    yield cy.pays(gus, ten, on=saturday, id="part-gus").recorded_by(cy, at=evening).focus_on(ana)
    yield expect(
        ana.owes(thirty),
        dev.can_collect(ten),
        group.has_payment_count(2, sender=ana, recipient=dev),
        group.has_payment_total(twenty, sender=ana, recipient=dev),
    )
    last = (
        repeated,
        transfer(ana, eli, twenty),
        transfer(bo, gus, twenty),
        transfer(cy, flo, thirty),
    )
    yield from close_out(last, 8, dollars(120))
    yield expect(
        group.has_payment_count(3, sender=ana, recipient=dev),
        group.has_payment_total(thirty, sender=ana, recipient=dev),
    )


def finale(amount: Money) -> Steps:
    """Bo follows a full suggestion, then Ana and Cy each send part of theirs."""
    bill = expense("finale")
    cards = {dev: twenty, eli: dollars(50), flo: dollars(80), gus: thirty}
    yield bill.charge(
        dollars(180), on=saturday, paid_by=cards, split={ana: 1, bo: 1, cy: 1}
    ).recorded_by(dev, at=evening)
    tail = (transfer(bo, flo, twenty), transfer(bo, gus, thirty), transfer(cy, flo, dollars(60)))
    first = (transfer(ana, dev, ten), transfer(ana, eli, dollars(50)))
    yield expect(
        bill.has_contributions(cards),
        bill.has_shares({buyer: dollars(60) for buyer in (ana, bo, cy)}),
        group.suggests(*first, transfer(bo, dev, ten), *tail),
    )
    yield bo.pays(dev, ten, on=saturday, id="bo").recorded_by(bo, at=evening)
    yield expect(group.suggests(*first, *tail))
    yield ana.pays(eli, thirty, on=saturday, id="ana").recorded_by(ana, at=evening)
    yield expect(group.suggests(first[0], transfer(ana, eli, twenty), *tail))
    yield cy.pays(flo, amount, on=saturday, id="cy").recorded_by(cy, at=evening).focus_on(bo)
    yield expect(
        bo.owes(dollars(50)),
        dev.can_collect(ten),
        group.has_payment_count(3),
        group.has_payment_total(ten, sender=bo, recipient=dev),
        group.has_payment_total(thirty, sender=ana, recipient=eli),
        group.has_payment_total(amount, sender=cy, recipient=flo),
    )


@scenario(id="finale.forty", start=show)
def case_required_repeat() -> Steps:
    """Cy sends Flo $40. The only four-payment finish sends another $10 from Bo to Dev."""
    yield from finale(dollars(40))
    last = (
        transfer(ana, gus, thirty),
        transfer(bo, dev, ten),
        transfer(bo, flo, dollars(40)),
        transfer(cy, eli, twenty),
    )
    yield from close_out(last, 7, dollars(180))
    yield expect(
        group.has_payment_count(2, sender=bo, recipient=dev),
        group.has_payment_total(twenty, sender=bo, recipient=dev),
    )


@scenario(id="finale.short", start=show)
def case_keep_list() -> Steps:
    """Cy sends $39.99. Everyone keeps the same recipients."""
    yield from finale(cents(3999))
    last = (
        transfer(ana, dev, ten),
        transfer(ana, eli, twenty),
        transfer(bo, flo, twenty),
        transfer(bo, gus, thirty),
        transfer(cy, flo, cents(2001)),
    )
    yield from close_out(last, 8, dollars(180))
    yield expect(
        group.has_payment_count(1, sender=bo, recipient=dev),
        group.has_payment_total(ten, sender=bo, recipient=dev),
    )


dinner = expense("dinner")
early = instant("2026-12-12 18:00Z")
late = instant("2026-12-12 19:00Z")


def forgotten_dinner() -> Steps:
    """Eli remembers a separate meal for Dev and Eli between Ana's two payments."""
    yield (
        eli.pays_for(dinner.id, twenty, on=saturday, split={dev: 1, eli: 1})
        .recorded_by(eli, at=late)
        .focus_on(ana, note="Neither Ana nor Cy took part in dinner.")
    )
    yield expect(
        dinner.has_contributions({eli: twenty}),
        dinner.has_shares({dev: ten, eli: ten}),
        expense("tickets").has_shares({ana: dollars(60), bo: dollars(40)}),
        group.has_payment_count(1),
        bo.owes(dollars(40)),
        eli.can_collect(dollars(40)),
    )


@scenario(id="tickets.cy_before_dinner", start=club)
def case_cy_before_dinner() -> Steps:
    """Ana pays Cy $10. A late dinner makes that exact transfer necessary again."""
    yield tickets()
    yield ana.pays(cy, ten, on=saturday, id="first").recorded_by(ana, at=early)
    yield expect(
        ana.owes(dollars(50)),
        cy.can_collect(ten),
        group.suggests(
            transfer(ana, dev, dollars(50)), transfer(bo, cy, ten), transfer(bo, eli, thirty)
        ),
    )
    yield from forgotten_dinner()
    yield expect(
        group.has_payment_total(ten, sender=ana, recipient=cy),
        ana.owes(dollars(50)),
        cy.can_collect(ten),
        dev.can_collect(dollars(40)),
    )
    yield from close_out(
        (to_cy, transfer(ana, dev, dollars(40)), transfer(bo, eli, dollars(40))), 4, dollars(100)
    )
    yield expect(
        group.has_payment_count(2, sender=ana, recipient=cy),
        group.has_payment_total(twenty, sender=ana, recipient=cy),
        group.has_payment_total(dollars(60), sender=ana),
    )


@scenario(id="tickets.dev_before_dinner", start=club)
def case_dev_before_dinner() -> Steps:
    """Ana pays Dev first. After dinner Dev sends Cy $10 alongside Ana's $10."""
    yield tickets()
    yield ana.pays(dev, dollars(50), on=saturday, id="first").recorded_by(ana, at=early)
    yield expect(
        ana.owes(ten),
        cy.can_collect(twenty),
        dev.is_settled(),
        group.suggests(to_cy, transfer(bo, cy, ten), transfer(bo, eli, thirty)),
    )
    yield from forgotten_dinner()
    yield expect(
        group.has_payment_total(dollars(50), sender=ana, recipient=dev),
        ana.owes(ten),
        cy.can_collect(twenty),
        dev.owes(ten),
    )
    yield from close_out(
        (to_cy, transfer(bo, eli, dollars(40)), transfer(dev, cy, ten)), 4, dollars(110)
    )
    yield expect(
        group.has_payment_count(1, sender=ana, recipient=cy),
        group.has_payment_total(ten, sender=ana, recipient=cy),
        group.has_payment_total(ten, sender=dev, recipient=cy),
        group.has_payment_total(dollars(60), sender=ana),
    )


def tickets_and_drink() -> Steps:
    cards = {cy: thirty, dev: ten, eli: ten}
    yield (
        expense("passes")
        .charge(dollars(50), on=saturday, paid_by=cards, split={ana: 3, bo: 2})
        .recorded_by(cy, at=early)
    )
    yield expect(
        group.suggests(transfer(ana, cy, thirty), transfer(bo, dev, ten), transfer(bo, eli, ten))
    )
    yield (
        cy.pays_for("drink", dollars(5), on=saturday, split={bo: 1})
        .recorded_by(cy, at=late)
        .with_note("Bo has already sent Dev and Eli $10 each. Neither payment is on record.")
    )
    yield expect(
        group.has_payment_count(0),
        ana.owes(thirty),
        bo.owes(dollars(25)),
        group.suggests(
            to_cy, transfer(ana, dev, ten), transfer(ana, eli, ten), transfer(bo, cy, dollars(25))
        ),
    )


bo_dev = bo.pays(dev, ten, on=saturday, id="dev").recorded_by(bo, at=evening)
bo_eli = bo.pays(eli, ten, on=saturday, id="eli").recorded_by(bo, at=evening)
drink = transfer(bo, cy, dollars(5))


@scenario(id="drink.taking_turns", start=club)
def case_taking_turns() -> Steps:
    """Ana records $10 to Cy and gets the same instruction back twice."""
    yield from tickets_and_drink()
    yield bo_dev.with_note("Ana sent Cy $10 before Bo entered his first payment.")
    yield expect(
        group.suggests(
            transfer(ana, cy, twenty), transfer(ana, eli, ten), transfer(bo, cy, dollars(15))
        )
    )
    yield (
        ana.pays(cy, ten, on=saturday, id="first")
        .recorded_by(ana, at=evening)
        .focus_on(ana, note="Ana records the $10 she sent. The next $10 is still due.")
    )
    yield expect(
        group.has_payment_total(ten, sender=ana, recipient=cy),
        ana.owes(twenty),
        group.suggests(to_cy, transfer(ana, eli, ten), transfer(bo, cy, dollars(15))),
    )
    yield bo_eli.with_note("Ana sent Cy a second $10 before Bo entered his other payment.")
    yield expect(group.suggests(transfer(ana, cy, twenty), drink))
    yield ana.pays(cy, ten, on=saturday, id="second").recorded_by(ana, at=evening)
    yield expect(group.has_payment_total(twenty, sender=ana, recipient=cy), ana.owes(ten))
    yield from close_out((to_cy, drink), 6, dollars(55))
    yield expect(
        group.has_payment_count(3, sender=ana, recipient=cy),
        group.has_payment_total(thirty, sender=ana, recipient=cy),
    )


@scenario(id="drink.wait", start=club)
def case_wait() -> Steps:
    """Ana checks after both entries and sends Cy the $30 all at once."""
    yield from tickets_and_drink()
    yield bo_dev
    yield bo_eli.focus_on(ana, note="Ana waits for Bo to record both payments before checking.")
    yield expect(group.has_payment_total(twenty, sender=bo), ana.owes(thirty))
    yield from close_out((transfer(ana, cy, thirty), drink), 4, dollars(55))
    yield expect(
        group.has_payment_count(1, sender=ana, recipient=cy),
        group.has_payment_total(thirty, sender=ana, recipient=cy),
    )
