"""Member order breaks ties in both shares and settlement suggestions.

Related design

- [Member order](../../design/groups.md#identity)
- [Rounding shares](../../design/splits.md#rounding)
- [Settlement ties](../../design/settlement.md#ties)
- [Paying a suggestion](../../design/settlement.md#stability)
"""

from casebook import (
    Steps,
    cents,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    expense,
    group,
    instant,
    member,
    scenario,
    suggested_payment,
)

zoe, cy, dev = member("Zoe", id=2), member("Cy", id=3), member("Dev", id=4)
alex = member("Alex", id=10)
saturday = day("2026-10-10")


@scenario(
    id="settlement.two_digit_member_ids",
    start=circle("Friends", members=(alex, dev, cy, zoe)),
)
def case_two_digit_member_ids() -> Steps:
    """Zoe pays Cy for dinner. Next time Tabacus suggests Cy pay Zoe.

    Zoe has ID 2 and Alex has ID 10. Zoe comes first as a sender,
    gets the extra cent after a correction and comes first as a recipient.
    """
    dinner, next_meal = expense("dinner"), expense("next-meal")
    hundred, extra = dollars(100), cents(10_001)
    split = equal_weights(alex, dev, cy, zoe)
    cards = {dev: dollars(200), cy: dollars(200)}
    yield (
        dinner.costs(dollars(400), on=saturday, contributions=cards, split=split)
        .recorded_by(cy, at=instant("2026-10-10 19:00Z"))
        .focus_on(zoe)
    )
    yield expect(
        dinner.has_shares(dict.fromkeys(split, hundred)),
        zoe.owes(hundred),
        alex.owes(hundred),
        cy.can_collect(hundred),
        dev.can_collect(hundred),
        group.suggests(suggested_payment(zoe, cy, hundred), suggested_payment(alex, dev, hundred)),
    )

    revised = {dev: dollars(200), cy: cents(20_001)}
    yield dinner.correct(final_cost=cents(40_001), contributions=revised).recorded_by(
        cy, at=instant("2026-10-10 19:05Z")
    )
    yield expect(
        dinner.has_contributions(revised),
        dinner.has_shares({zoe: extra, alex: hundred, cy: hundred, dev: hundred}),
        group.suggests(suggested_payment(zoe, cy, extra), suggested_payment(alex, dev, hundred)),
    )
    yield zoe.pays(cy, extra, on=saturday, id="zoe").recorded_by(
        zoe, at=instant("2026-10-10 19:10Z")
    )
    yield alex.pays(dev, hundred, on=saturday, id="alex").recorded_by(
        alex, at=instant("2026-10-10 19:15Z")
    )
    yield expect(
        group.has_payment_count(2),
        group.has_payment_total(cents(20_001)),
        group.everyone_is_settled(),
        group.suggests(),
    )

    yield next_meal.costs(
        dollars(400),
        on=day("2026-11-14"),
        contributions={alex: dollars(200), zoe: dollars(200)},
        split=split,
    ).recorded_by(alex, at=instant("2026-11-14 19:00Z"))
    yield expect(
        next_meal.has_shares(dict.fromkeys(split, hundred)),
        cy.owes(hundred),
        dev.owes(hundred),
        zoe.can_collect(hundred),
        alex.can_collect(hundred),
        group.suggests(suggested_payment(cy, zoe, hundred), suggested_payment(dev, alex, hundred)),
    )


diners = tuple(
    member(name, id=i)
    for i, name in enumerate(
        ("Ana", "Bo", "Cy", "Dev", "Eli", "Flo", "Gus", "Hal", "Ivy", "Jo", "Kim", "Lee"), 1
    )
)


@scenario(id="settlement.twelve_diners", start=circle("Club", members=diners))
def case_twelve_diners() -> Steps:
    """Lee owes Ana $8.33 both before and after Bo sends the first reimbursement.

    Ana covers the $100 order. IDs 1 to 4 get one extra cent
    each. All eleven friends owe her money, including Lee at ID 12.
    """
    ana, bo, *_, lee = diners
    pizza = expense("pizza")
    shares = dict.fromkeys(diners[:4], cents(834)) | dict.fromkeys(diners[4:], cents(833))
    rest = tuple(suggested_payment(person, ana, shares[person]) for person in diners[2:])
    yield (
        ana.pays_for(pizza.id, dollars(100), on=saturday, split=equal_weights(*diners))
        .recorded_by(ana, at=instant("2026-10-10 18:00Z"))
        .focus_on(lee)
    )
    yield expect(
        pizza.has_shares(shares),
        ana.can_collect(cents(9_166)),
        bo.owes(cents(834)),
        lee.owes(cents(833)),
        group.suggests(suggested_payment(bo, ana, cents(834)), *rest),
    )
    yield bo.pays(ana, cents(834), on=saturday, id="first").recorded_by(
        bo, at=instant("2026-10-10 18:05Z")
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(cents(834), sender=bo, recipient=ana),
        bo.is_settled(),
        ana.can_collect(cents(8_332)),
        lee.owes(cents(833)),
        group.suggests(*rest),
    )
