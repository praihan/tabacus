"""Use the full member list and numeric IDs when dividing a dinner bill."""

from casebook import (
    Member,
    Steps,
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

zoe, cy, dev = member("Zoe", id=2), member("Cy", id=3), member("Dev", id=4)
nine, ten = member("Alex", id=9), member("Alex", id=10)
first, second = day("2026-10-10"), day("2026-11-14")
dinner = expense("dinner")
next_meal = expense("next-meal")
hundred = dollars(100)
extra = cents(10001)


def two_meals(alex: Member) -> Steps:
    """Two pairs of friends take turns covering dinner for all four."""
    split = equal_shares(alex, dev, cy, zoe)
    cards = {dev: dollars(200), cy: dollars(200)}
    yield (
        dinner.charge(dollars(400), on=first, paid_by=cards, split=split)
        .recorded_by(cy, at=instant("2026-10-10 19:00Z"))
        .focus_on(zoe)
    )
    yield expect(
        dinner.has_shares(dict.fromkeys(split, hundred)),
        zoe.owes(hundred),
        alex.owes(hundred),
        cy.can_collect(hundred),
        dev.can_collect(hundred),
        group.suggests(transfer(zoe, cy, hundred), transfer(alex, dev, hundred)),
    )

    revised = {dev: dollars(200), cy: cents(20001)}
    yield dinner.correct_charge(cents(40001), paid_by=revised).recorded_by(
        cy, at=instant("2026-10-10 19:05Z")
    )
    yield expect(
        dinner.has_contributions(revised),
        dinner.has_shares({zoe: extra, alex: hundred, cy: hundred, dev: hundred}),
        group.suggests(transfer(zoe, cy, extra), transfer(alex, dev, hundred)),
    )
    yield zoe.pays(cy, extra, on=first, id="zoe").recorded_by(zoe, at=instant("2026-10-10 19:10Z"))
    yield alex.pays(dev, hundred, on=first, id="alex").recorded_by(
        alex, at=instant("2026-10-10 19:15Z")
    )
    yield expect(
        group.has_payment_count(2),
        group.has_payment_total(cents(20001)),
        group.everyone_is_settled(),
        group.suggests(),
    )

    yield next_meal.charge(
        dollars(400), on=second, paid_by={alex: dollars(200), zoe: dollars(200)}, split=split
    ).recorded_by(alex, at=instant("2026-11-14 19:00Z"))
    yield expect(
        next_meal.has_shares(dict.fromkeys(split, hundred)),
        cy.owes(hundred),
        dev.owes(hundred),
        zoe.can_collect(hundred),
        alex.can_collect(hundred),
        group.suggests(transfer(cy, zoe, hundred), transfer(dev, alex, hundred)),
    )


@scenario(id="dinner.ten", start=circle("Friends", members=(ten, dev, cy, zoe)))
def case_ten() -> Steps:
    """Zoe has ID 2 and Alex has ID 10. Zoe pays Cy and is due $100 from Cy next time."""
    yield from two_meals(ten)


@scenario(id="dinner.nine", start=circle("Friends", members=(nine, dev, cy, zoe)))
def case_nine() -> Steps:
    """With Alex at ID 9, Zoe and Cy still settle with one another."""
    yield from two_meals(nine)


diners = tuple(
    member(name, id=i)
    for i, name in enumerate(
        ("Ana", "Bo", "Cy", "Dev", "Eli", "Flo", "Gus", "Hal", "Ivy", "Jo", "Kim", "Lee"), 1
    )
)


@scenario(id="dinner.twelve", start=circle("Club", members=diners))
def case_twelve() -> Steps:
    """Lee owes Ana $8.33 both before and after Bo sends the first reimbursement.

    Ana covers the $100 order. IDs 1 to 4 get one extra cent
    each. All eleven friends owe her money, including Lee at ID 12.
    """
    ana, bo, *_, lee = diners
    pizza = expense("pizza")
    shares = dict.fromkeys(diners[:4], cents(834)) | dict.fromkeys(diners[4:], cents(833))
    rest = tuple(transfer(person, ana, shares[person]) for person in diners[2:])
    yield (
        ana.pays_for(pizza.id, hundred, on=first, split=equal_shares(*diners))
        .recorded_by(ana, at=instant("2026-10-10 18:00Z"))
        .focus_on(lee)
    )
    yield expect(
        pizza.has_shares(shares),
        ana.can_collect(cents(9166)),
        bo.owes(cents(834)),
        lee.owes(cents(833)),
        group.suggests(transfer(bo, ana, cents(834)), *rest),
    )
    yield bo.pays(ana, cents(834), on=first, id="first").recorded_by(
        bo, at=instant("2026-10-10 18:05Z")
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(cents(834), sender=bo, recipient=ana),
        bo.is_settled(),
        ana.can_collect(cents(8332)),
        lee.owes(cents(833)),
        group.suggests(*rest),
    )
