"""Members can make suggested payments in any order.

Related design

- [Settlement plans](../../design/settlement.md#plans)
- [Member order](../../design/groups.md#identity)
- [Stability](../../design/settlement.md#stability)
- [Changes to suggested recipients](../../design/settlement.md#recipients)
"""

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
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya

leo = member("Leo", id=3)
home = circle("Home", members=(jo, maya, leo))


@scenario(id="settlement.second_recipient_first", start=home)
def case_second_recipient_first() -> Steps:
    """Jo pays the second recipient first and still owes Maya $30."""
    saturday = day("2026-10-10")
    yield maya.pays_for("supplies", dollars(30), on=saturday, split={jo: 1}).recorded_by(
        maya, at=instant("2026-10-10 10:00Z")
    )
    yield leo.pays_for("groceries", dollars(20), on=saturday, split={jo: 1}).recorded_by(
        leo, at=instant("2026-10-10 11:00Z")
    )
    yield expect(
        group.suggests(
            suggested_payment(jo, maya, dollars(30)), suggested_payment(jo, leo, dollars(20))
        )
    )

    yield jo.pays(leo, dollars(20), on=saturday, id="groceries-paid").recorded_by(
        jo, at=instant("2026-10-10 12:00Z")
    )
    yield expect(
        leo.is_settled(),
        jo.owes(dollars(30)),
        group.suggests(suggested_payment(jo, maya, dollars(30))),
    )

    yield jo.pays(maya, dollars(30), on=saturday, id="supplies-paid").recorded_by(
        jo, at=instant("2026-10-10 13:00Z")
    )
    yield expect(group.everyone_is_settled())


ana, bo, cy, dev, eli, flo = (
    member(n, id=i) for i, n in enumerate(("Ana", "Bo", "Cy", "Dev", "Eli", "Flo"), 1)
)
saturday = day("2026-10-10")


@scenario(
    id="settlement.other_payments_remain",
    start=circle("Life jackets", members=(flo, eli, dev, cy, bo, ana)),
)
def case_other_payments_remain() -> Steps:
    """Ana makes her second suggested payment first.

    Both Ana and Eli still have outstanding balances. Every other
    suggestion remains unchanged, including both of Bo's payments.
    """
    yield (
        expense("jackets")
        .charge(
            dollars(60),
            on=saturday,
            contributions={dev: dollars(21), eli: dollars(21), flo: dollars(18)},
            split={ana: 12, bo: 3, cy: 5},
        )
        .recorded_by(eli, at=instant("2026-10-10 11:00Z"))
        .focus_on(bo)
    )
    first = suggested_payment(ana, dev, dollars(21))
    second = suggested_payment(ana, eli, dollars(15))
    rest = (
        suggested_payment(bo, eli, dollars(6)),
        suggested_payment(bo, flo, dollars(3)),
        suggested_payment(cy, flo, dollars(15)),
    )
    yield expect(
        group.has_balances(
            {
                ana: dollars(-36),
                bo: dollars(-9),
                cy: dollars(-15),
                dev: dollars(21),
                eli: dollars(21),
                flo: dollars(18),
            }
        ),
        group.suggests(first, second, *rest),
    )

    yield ana.pays(eli, dollars(15), on=saturday, id="ana-eli").recorded_by(
        ana, at=instant("2026-10-10 11:15Z")
    )
    yield expect(
        group.has_payment_total(dollars(15), sender=ana, recipient=eli),
        ana.owes(dollars(21)),
        eli.can_collect(dollars(6)),
        bo.owes(dollars(9)),
        group.suggests(first, *rest),
    )


@scenario(
    id="settlement.school_play",
    start=circle("School play", members=(bo, ana, cy, dev, eli, flo)),
)
def case_school_play() -> Steps:
    """Bo still has three payments to make after Ana pays Flo.

    Four parents buy eleven $10 scripts. Ana's class takes four and Bo's
    takes seven. Both can repay Flo's $40 in full. Ana's lower member ID
    gives her that payment even though Bo owes more.
    """
    monday = day("2026-09-07")
    scripts = expense("scripts")
    cards = {cy: dollars(20), dev: dollars(30), eli: dollars(20), flo: dollars(40)}
    yield scripts.charge(
        dollars(110), on=monday, contributions=cards, split={bo: 7, ana: 4}
    ).recorded_by(dev, at=instant("2026-09-07 10:00Z"))
    to_cy = suggested_payment(bo, cy, dollars(20))
    to_dev = suggested_payment(bo, dev, dollars(30))
    to_eli = suggested_payment(bo, eli, dollars(20))
    yield expect(
        scripts.has_contributions(cards),
        scripts.has_shares({ana: dollars(40), bo: dollars(70)}),
        ana.owes(dollars(40)),
        bo.owes(dollars(70)),
        cy.can_collect(dollars(20)),
        dev.can_collect(dollars(30)),
        eli.can_collect(dollars(20)),
        flo.can_collect(dollars(40)),
        group.has_payment_count(0),
        group.suggests(suggested_payment(ana, flo, dollars(40)), to_cy, to_dev, to_eli),
    )

    yield (
        ana.pays(flo, dollars(40), on=monday, id="flo")
        .recorded_by(ana, at=instant("2026-09-07 11:00Z"))
        .focus_on(bo, note="Ana sends Flo $40 first.")
    )
    yield expect(
        group.has_payment_total(dollars(40), sender=ana, recipient=flo),
        ana.is_settled(),
        flo.is_settled(),
        bo.owes(dollars(70)),
        group.suggests(to_cy, to_dev, to_eli),
    )

    noon = instant("2026-09-07 12:00Z")
    yield bo.pays(cy, dollars(20), on=monday, id="cy").recorded_by(bo, at=noon)
    yield expect(bo.owes(dollars(50)), group.suggests(to_dev, to_eli))
    yield bo.pays(dev, dollars(30), on=monday, id="dev").recorded_by(bo, at=noon)
    yield expect(bo.owes(dollars(20)), eli.can_collect(dollars(20)), group.suggests(to_eli))
    yield bo.pays(eli, dollars(20), on=monday, id="eli").recorded_by(bo, at=noon)
    yield expect(
        group.has_payment_count(4),
        group.has_payment_count(1, sender=ana),
        group.has_payment_count(3, sender=bo),
        group.has_payment_total(dollars(110)),
        group.has_payment_total(dollars(40), sender=ana),
        group.has_payment_total(dollars(70), sender=bo),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(
    id="settlement.suggestion_returns_after_dinner",
    start=circle("Concert tickets", members=(ana, bo, cy, dev, eli)),
)
def case_suggestion_returns_after_dinner() -> Steps:
    """Ana pays Cy $10. A late dinner brings back the same suggestion.

    Neither Ana nor Cy shared the dinner. Ana still owes $50, but now
    $10 of it goes to Cy and the other $40 goes to Dev.
    """
    concert_day = day("2026-12-12")
    tickets = expense("tickets")
    yield tickets.charge(
        dollars(100),
        on=concert_day,
        contributions={cy: dollars(20), dev: dollars(50), eli: dollars(30)},
        split={ana: 3, bo: 2},
    ).recorded_by(cy, at=instant("2026-12-12 12:00Z"))
    to_cy = suggested_payment(ana, cy, dollars(10))
    remaining = (
        suggested_payment(ana, dev, dollars(50)),
        suggested_payment(bo, cy, dollars(10)),
        suggested_payment(bo, eli, dollars(30)),
    )
    yield expect(group.suggests(to_cy, *remaining))

    yield ana.pays(cy, dollars(10), on=concert_day, id="first").recorded_by(
        ana, at=instant("2026-12-12 18:00Z")
    )
    yield expect(ana.owes(dollars(50)), cy.can_collect(dollars(10)), group.suggests(*remaining))

    dinner = expense("dinner")
    yield (
        eli.pays_for(dinner.id, dollars(20), on=concert_day, split={dev: 1, eli: 1})
        .recorded_by(eli, at=instant("2026-12-12 19:00Z"))
        .focus_on(ana)
    )
    to_dev = suggested_payment(ana, dev, dollars(40))
    to_eli = suggested_payment(bo, eli, dollars(40))
    yield expect(
        dinner.has_contributions({eli: dollars(20)}),
        dinner.has_shares({dev: dollars(10), eli: dollars(10)}),
        tickets.has_shares({ana: dollars(60), bo: dollars(40)}),
        group.has_payment_count(1),
        group.has_payment_total(dollars(10), sender=ana, recipient=cy),
        ana.owes(dollars(50)),
        cy.can_collect(dollars(10)),
        bo.owes(dollars(40)),
        dev.can_collect(dollars(40)),
        eli.can_collect(dollars(40)),
        group.suggests(to_cy, to_dev, to_eli),
    )

    evening = instant("2026-12-12 20:00Z")
    yield ana.pays(cy, dollars(10), on=concert_day, id="second").recorded_by(ana, at=evening)
    yield expect(
        group.has_payment_count(2, sender=ana, recipient=cy),
        group.has_payment_total(dollars(20), sender=ana, recipient=cy),
        cy.is_settled(),
        ana.owes(dollars(40)),
        group.suggests(to_dev, to_eli),
    )
    yield ana.pays(dev, dollars(40), on=concert_day, id="ana-dev").recorded_by(ana, at=evening)
    yield expect(group.suggests(to_eli))
    yield bo.pays(eli, dollars(40), on=concert_day, id="bo-eli").recorded_by(bo, at=evening)
    yield expect(
        group.has_payment_count(4),
        group.has_payment_total(dollars(100)),
        group.has_payment_total(dollars(60), sender=ana),
        group.everyone_is_settled(),
        group.suggests(),
    )
