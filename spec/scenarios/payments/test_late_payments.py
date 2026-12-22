"""A payment still counts when a later expense changes the sender's or recipient's balance.

Related design

- [Recording payments](../../design/payments.md#recording)
- [Current balances](../../design/balances.md#calculation)
- [Late expenses](../../design/settlement.md#late-expenses-and-corrections)
- [Settlement plans](../../design/settlement.md#plans)
"""

from casebook import (
    Steps,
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
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya

lee = member("Lee", id=3)
weekend = circle("Weekend", members=(maya, jo, lee))
friday = day("2026-10-09")
rooms = expense("rental")
lunch = maya.pays_for(
    "lunch", dollars(90), on=friday, split=equal_shares(maya, jo, lee)
).recorded_by(maya, at=instant("2026-10-09 12:30Z"))
from_jo = jo.pays(maya, dollars(30), on=friday, id="jo").recorded_by(
    maya, at=instant("2026-10-09 20:00Z")
)
from_lee = lee.pays(maya, dollars(30), on=friday, id="lee").recorded_by(
    maya, at=instant("2026-10-09 20:01Z")
)
two_payments = (
    group.has_payment_count(2),
    group.has_payment_total(dollars(60)),
    group.has_payment_total(dollars(30), sender=jo, recipient=maya),
    group.has_payment_total(dollars(30), sender=lee, recipient=maya),
)


def check_in(*, lee_nights: int) -> Steps:
    """Both friends pay for lunch before check-in. Maya enters those payments at night."""
    yield lunch
    yield expect(
        group.suggests(
            suggested_payment(jo, maya, dollars(30)), suggested_payment(lee, maya, dollars(30))
        )
    )
    yield rooms.charge(
        dollars(240),
        on=friday,
        contributions={jo: dollars(110), lee: dollars(130)},
        split={maya: 1, jo: 1, lee: lee_nights},
    ).recorded_by(lee, at=instant("2026-10-09 16:00Z"))
    yield expect(group.has_payment_count(0))


@scenario(id="payments.lunch_after_check_in", start=weekend)
def case_lunch_after_check_in() -> Steps:
    """Jo is settled when Maya records her $30 lunch payment. Jo can now collect $30.

    Jo and Lee paid Maya before check-in. They each stayed one night.
    Maya records both transfers after Lee enters the rental.
    """
    yield from check_in(lee_nights=1)
    yield expect(
        rooms.has_shares({maya: dollars(80), jo: dollars(80), lee: dollars(80)}),
        jo.is_settled(),
        maya.owes(dollars(20)),
        lee.can_collect(dollars(20)),
        group.suggests(suggested_payment(maya, lee, dollars(20))),
    )
    yield from_jo.focus_on(jo)
    yield expect(
        group.has_payment_total(dollars(30), sender=jo, recipient=maya),
        maya.owes(dollars(50)),
        jo.can_collect(dollars(30)),
        lee.can_collect(dollars(20)),
        group.suggests(
            suggested_payment(maya, jo, dollars(30)), suggested_payment(maya, lee, dollars(20))
        ),
    )
    yield from_lee
    yield expect(
        *two_payments,
        maya.owes(dollars(80)),
        jo.can_collect(dollars(30)),
        lee.can_collect(dollars(50)),
        group.suggests(
            suggested_payment(maya, jo, dollars(30)), suggested_payment(maya, lee, dollars(50))
        ),
    )


@scenario(id="payments.lee_stays_longer", start=weekend)
def case_lee_stays_longer() -> Steps:
    """Maya is settled when she records Jo's $30 lunch payment. She now owes Jo $30.

    Lee stayed two nights. Jo and Lee each sent Maya $30 before
    check-in, and Maya records both payments after the rental.
    """
    yield from check_in(lee_nights=2)
    yield expect(
        rooms.has_shares({maya: dollars(60), jo: dollars(60), lee: dollars(120)}),
        maya.is_settled(),
        jo.can_collect(dollars(20)),
        lee.owes(dollars(20)),
        group.suggests(suggested_payment(lee, jo, dollars(20))),
    )
    yield from_jo.focus_on(maya)
    yield expect(
        group.has_payment_total(dollars(30), sender=jo, recipient=maya),
        maya.owes(dollars(30)),
        jo.can_collect(dollars(50)),
        lee.owes(dollars(20)),
        group.suggests(
            suggested_payment(maya, jo, dollars(30)), suggested_payment(lee, jo, dollars(20))
        ),
    )
    yield from_lee
    yield expect(
        *two_payments,
        maya.owes(dollars(60)),
        jo.can_collect(dollars(50)),
        lee.can_collect(dollars(10)),
        group.suggests(
            suggested_payment(maya, jo, dollars(50)), suggested_payment(maya, lee, dollars(10))
        ),
    )


@scenario(id="payments.lees_train_fare", start=circle("Theatre", members=(maya, jo, lee)))
def case_lees_train_fare() -> Steps:
    """Lee records Jo's $30 payment to Maya. The plan now directs all $90 to Jo.

    Jo sends Maya $30 for a show on Thursday. On Friday Jo buys Lee a
    train ticket before anyone records Thursday's payment. Both Jo and
    Maya have money to collect when Lee enters it.
    """
    thursday = day("2026-11-05")
    show = maya.pays_for("show", dollars(30), on=thursday, split={jo: 1}).recorded_by(
        maya, at=instant("2026-11-05 10:00Z")
    )
    yield show
    yield expect(group.suggests(suggested_payment(jo, maya, dollars(30))))
    train = jo.pays_for("train", dollars(90), on=day("2026-11-06"), split={lee: 1}).recorded_by(
        jo, at=instant("2026-11-06 07:00Z")
    )
    yield train
    yield expect(
        group.has_payment_count(0),
        maya.can_collect(dollars(30)),
        jo.can_collect(dollars(60)),
        lee.owes(dollars(90)),
        group.suggests(
            suggested_payment(lee, maya, dollars(30)), suggested_payment(lee, jo, dollars(60))
        ),
    )

    sent = payment("paid-show")
    recorded = instant("2026-11-06 08:00Z")
    entry = jo.pays(maya, dollars(30), on=thursday, id=sent.id).recorded_by(lee, at=recorded)
    yield entry.focus_on(lee)
    yield expect(
        group.has_history(show, train, entry),
        sent.was_paid_on(thursday),
        sent.was_recorded_by(lee, at=recorded),
        group.has_payment_count(1),
        group.has_payment_total(dollars(30), sender=jo, recipient=maya),
        group.has_payment_count(0, sender=lee),
        lee.owes(dollars(90)),
        maya.is_settled(),
        jo.can_collect(dollars(90)),
        group.suggests(suggested_payment(lee, jo, dollars(90))),
    )


ana, bo, cy = member("Ana", id=1), member("Bo", id=2), member("Cy", id=3)


@scenario(id="payments.three_movie_nights", start=circle("Movies", members=(ana, bo, cy)))
def case_three_movie_nights() -> Steps:
    """The tickets balance until Ana records the $15 that Cy sent her a week earlier."""
    yield ana.pays_for(
        "comedy", dollars(30), on=day("2026-10-02"), split=equal_shares(ana, bo)
    ).recorded_by(ana, at=instant("2026-10-02 18:00Z"))
    yield expect(group.suggests(suggested_payment(bo, ana, dollars(15))))

    yield bo.pays_for(
        "thriller", dollars(30), on=day("2026-10-09"), split=equal_shares(bo, cy)
    ).recorded_by(bo, at=instant("2026-10-09 18:00Z"))
    yield expect(
        ana.can_collect(dollars(15)),
        bo.is_settled(),
        cy.owes(dollars(15)),
        group.suggests(suggested_payment(cy, ana, dollars(15))),
    )

    yield (
        cy.pays_for("drama", dollars(30), on=day("2026-10-16"), split=equal_shares(cy, ana))
        .recorded_by(cy, at=instant("2026-10-16 18:00Z"))
        .focus_on(cy)
    )
    yield expect(
        expense("drama").has_shares({cy: dollars(15), ana: dollars(15)}),
        group.has_payment_count(0),
        group.everyone_is_settled(),
        group.suggests(),
    )

    # Cy followed the second week's suggestion. Ana enters that payment a week late.
    yield cy.pays(ana, dollars(15), on=day("2026-10-09"), id="tickets").recorded_by(
        ana, at=instant("2026-10-16 21:00Z")
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(dollars(15), sender=cy, recipient=ana),
        payment("tickets").was_paid_on(day("2026-10-09")),
        ana.owes(dollars(15)),
        bo.is_settled(),
        cy.can_collect(dollars(15)),
        group.suggests(suggested_payment(ana, cy, dollars(15))),
    )
