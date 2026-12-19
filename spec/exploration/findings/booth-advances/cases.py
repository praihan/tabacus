"""The same booth fee and five payments can be entered on either side of one another."""

from casebook import (
    Steps,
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

ana, bo, cy, dev, eli, flo, gus, hal = (
    member(name, id=i)
    for i, name in enumerate(("Ana", "Bo", "Cy", "Dev", "Eli", "Flo", "Gus", "Hal"), 1)
)
club = circle("Market", members=(ana, bo, cy, dev, eli, flo, gus, hal))
saturday = day("2026-12-12")
noon = instant("2026-12-12 12:00Z")
booth = expense("booth")
cards = {flo: dollars(20), gus: dollars(40), hal: dollars(30)}
shares = {ana: 3, bo: 1, cy: 1, dev: 2, eli: 2}
fee = booth.charge(dollars(90), on=saturday, paid_by=cards, split=shares).recorded_by(flo, at=noon)
money = (
    (ana, gus, 30),
    (bo, gus, 10),
    (cy, hal, 10),
    (dev, flo, 20),
    (eli, hal, 20),
)
payments = tuple(
    person.pays(organizer, dollars(amount), on=saturday, id=person.name).recorded_by(
        organizer, at=noon
    )
    for person, organizer, amount in money
)
recorded = expect(
    group.has_payment_count(5),
    group.has_payment_total(dollars(90)),
    *(
        group.has_payment_total(dollars(amount), sender=person, recipient=organizer)
        for person, organizer, amount in money
    ),
)
final = expect(
    booth.has_contributions(cards),
    booth.has_shares({person: dollars(count * 10) for person, count in shares.items()}),
    group.everyone_is_settled(),
    group.suggests(),
)


@scenario(id="booth.advances", start=club)
def case_advances() -> Steps:
    """Before the booth fee is entered, none of the suggestions reverses a recorded pair."""
    yield from payments[:-1]
    yield expect(
        group.has_payment_count(4),
        group.has_payment_total(dollars(70)),
        group.suggests(
            transfer(flo, dev, dollars(20)),
            transfer(gus, ana, dollars(30)),
            transfer(gus, bo, dollars(10)),
            transfer(hal, cy, dollars(10)),
        ),
    )
    yield payments[-1].focus_on(flo)
    yield recorded
    yield expect(
        group.has_balances(
            {
                ana: dollars(30),
                bo: dollars(10),
                cy: dollars(10),
                dev: dollars(20),
                eli: dollars(20),
                flo: dollars(-20),
                gus: dollars(-40),
                hal: dollars(-30),
            }
        ),
        group.suggests(
            transfer(flo, bo, dollars(10)),
            transfer(flo, cy, dollars(10)),
            transfer(gus, dev, dollars(20)),
            transfer(gus, eli, dollars(20)),
            transfer(hal, ana, dollars(30)),
        ),
    )
    yield fee
    yield final
    yield expect(group.has_history(*payments, fee))


@scenario(id="booth.fee", start=club)
def case_fee() -> Steps:
    """When the fee is entered first, Tabacus suggests exactly the five payments people made."""
    yield fee.focus_on(flo)
    yield expect(
        group.has_payment_count(0),
        group.has_balances(
            {
                ana: dollars(-30),
                bo: dollars(-10),
                cy: dollars(-10),
                dev: dollars(-20),
                eli: dollars(-20),
                flo: dollars(20),
                gus: dollars(40),
                hal: dollars(30),
            }
        ),
        group.suggests(
            *(transfer(person, organizer, dollars(amount)) for person, organizer, amount in money)
        ),
    )
    yield from payments
    yield recorded
    yield final
    yield expect(group.has_history(fee, *payments))
