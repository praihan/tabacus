"""Ordinary payments and forgiveness count toward balances at their applied amounts.

Paying more than is owed gives the sender a credit.

Related design

- [Partial payments and overpayments](../../design/payments.md#amounts)
- [Debt forgiveness](../../design/payments.md#debt-forgiveness)
- [Payment IDs](../../design/payments.md#duplicates)
- [Recording payments](../../design/payments.md#recording)
- [Current balances](../../design/balances.md#calculation)
- [Settlement plans](../../design/settlement.md#plans)
"""

from casebook import (
    Fixture,
    PaymentKind,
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
    named_split,
    payment,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import september_rent_due


@scenario(id="payments.partial_rent", start=september_rent_due)
def case_partial_payment() -> Steps:
    """Paying $250 toward $400 of rent leaves $150 due"""
    yield expect(jo.owes(dollars(400)))

    yield jo.pays(maya, dollars(250), on=day("2026-09-29"), id="part-rent").recorded_by(
        jo, at=instant("2026-09-29 17:00Z")
    )

    yield expect(
        jo.owes(dollars(150)),
        maya.can_collect(dollars(150)),
        group.suggests(suggested_payment(jo, maya, dollars(150))),
    )


@scenario(id="payments.rent_overpayment", start=september_rent_due)
def case_overpayment() -> Steps:
    """Applying the full $420 to a $400 debt leaves Jo $20 to collect"""
    yield expect(jo.owes(dollars(400)))

    yield jo.pays(maya, dollars(420), on=day("2026-09-29"), id="rent-plus-credit").recorded_by(
        jo, at=instant("2026-09-29 17:00Z")
    )

    yield expect(
        jo.can_collect(dollars(20)),
        maya.owes(dollars(20)),
        group.suggests(suggested_payment(maya, jo, dollars(20))),
    )

    yield maya.pays(jo, dollars(20), on=day("2026-10-01"), id="return-credit").recorded_by(
        maya, at=instant("2026-10-01 12:00Z")
    )
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(2),
        group.has_payment_total(dollars(420), sender=jo, recipient=maya),
        group.has_payment_total(dollars(20), sender=maya, recipient=jo),
        group.suggests(),
    )


ana, bo = member("Ana", id=1), member("Bo", id=2)


@scenario(id="payments.forgiven_lunch", start=circle("Lunch", members=(ana, bo)))
def case_forgiven_lunch() -> Steps:
    """The 50¢ Ana forgave still counts after correcting the lunch bill."""
    saturday = day("2026-11-07")
    noon, evening = instant("2026-11-07 12:00Z"), instant("2026-11-07 18:00Z")
    lunch = expense("lunch")
    yield ana.pays_for(
        lunch.id, dollars(21), on=saturday, split=equal_weights(ana, bo)
    ).recorded_by(ana, at=noon)
    yield bo.pays(ana, dollars(10), on=saturday, id="cash").recorded_by(bo, at=noon)
    yield expect(bo.owes(cents(50)), ana.can_collect(cents(50)))

    rest = payment("remainder")
    yield ana.forgives(bo, cents(50), on=saturday, id=rest.id).recorded_by(ana, at=noon)
    yield expect(
        payment("cash").has_kind(PaymentKind.ORDINARY),
        rest.has_kind(PaymentKind.FORGIVENESS),
        rest.was_recorded_by(ana),
        group.has_payment_count(2),
        group.has_payment_total(cents(1050), sender=bo, recipient=ana),
        group.everyone_is_settled(),
        group.suggests(),
    )

    yield lunch.correct(dollars(20)).recorded_by(ana, at=evening).focus_on(bo)
    yield expect(
        rest.has_kind(PaymentKind.FORGIVENESS),
        rest.has_applied_amount(cents(50)),
        ana.owes(cents(50)),
        bo.can_collect(cents(50)),
        group.suggests(suggested_payment(ana, bo, cents(50))),
    )


@scenario(id="payments.festival_gift", start=circle("Festival", members=(ana, bo)))
def case_festival_gift() -> Steps:
    """Bo pays $40 and Ana forgives another $40. Bo still owes $20 for the festival pass.

    Ana's birthday gift needs its own payment ID even though the first
    entry records cash and the second records forgiveness.
    """
    saturday = day("2026-09-05")
    ticket = ana.pays_for("pass", dollars(100), on=saturday, split={bo: 1}).recorded_by(
        ana, at=instant("2026-09-05 10:00Z")
    )
    yield ticket
    cash, gift = payment("cash"), payment("gift")
    paid = bo.pays(ana, dollars(40), on=saturday, id=cash.id, note="Cash").recorded_by(
        bo, at=instant("2026-09-05 11:00Z")
    )
    yield paid
    ordinary = (
        cash.has_kind(PaymentKind.ORDINARY),
        cash.has_applied_amount(dollars(40)),
        cash.has_note("Cash"),
        cash.was_recorded_by(bo),
    )
    cash_only = expect(
        *ordinary,
        group.has_history(ticket, paid),
        group.has_payment_count(1),
        group.has_payment_total(dollars(40), sender=bo, recipient=ana),
        bo.owes(dollars(60)),
        ana.can_collect(dollars(60)),
        group.suggests(suggested_payment(bo, ana, dollars(60))),
    )
    yield cash_only

    noon = instant("2026-09-05 12:00Z")
    yield (
        ana.forgives(bo, dollars(40), on=saturday, id=cash.id, note="Birthday gift")
        .recorded_by(ana, at=noon)
        .expect_rejection(because="Duplicate payment ID in this circle.")
    )
    yield cash_only

    forgiven = ana.forgives(bo, dollars(40), on=saturday, id=gift.id, note="Birthday gift")
    entry = forgiven.recorded_by(ana, at=noon)
    yield entry.focus_on(bo)
    yield expect(
        *ordinary,
        gift.has_kind(PaymentKind.FORGIVENESS),
        gift.has_applied_amount(dollars(40)),
        gift.has_note("Birthday gift"),
        gift.was_recorded_by(ana),
        group.has_history(ticket, paid, entry),
        group.has_payment_count(2),
        group.has_payment_total(dollars(80), sender=bo, recipient=ana),
        bo.owes(dollars(20)),
        ana.can_collect(dollars(20)),
        group.suggests(suggested_payment(bo, ana, dollars(20))),
    )


cy, dev = member("Cy", id=3), member("Dev", id=4)


@scenario(id="payments.water_park", start=circle("Water park", members=(ana, bo, cy, dev)))
def case_water_park() -> Steps:
    """Cy can forgive Bo $40 even when the plan asks Ana to pay Cy.

    Cy pays for a locker initially assigned to Bo. Dev buys two passes
    for Ana's family and one for Bo. Later Bo corrects the agreement
    to share the locker with Ana.
    """
    saturday = day("2026-09-05")
    lockers = named_split("lockers")
    season = lockers.definition("season")
    rental, passes = expense("locker"), expense("passes")
    yield season.starts_on(day("2026-09-01"), weights={bo: 1}).recorded_by(
        bo, at=instant("2026-09-01 09:00Z")
    )
    yield cy.pays_for(rental.id, dollars(40), on=saturday, split=lockers).recorded_by(
        cy, at=instant("2026-09-05 10:00Z")
    )
    yield dev.pays_for(passes.id, dollars(60), on=saturday, split={ana: 2, bo: 1}).recorded_by(
        dev, at=instant("2026-09-05 10:05Z")
    )
    yield expect(
        rental.has_shares({bo: dollars(40)}),
        passes.has_shares({ana: dollars(40), bo: dollars(20)}),
        ana.owes(dollars(40)),
        bo.owes(dollars(60)),
        cy.can_collect(dollars(40)),
        dev.can_collect(dollars(60)),
        group.suggests(
            suggested_payment(ana, cy, dollars(40)), suggested_payment(bo, dev, dollars(60))
        ),
    )

    treat = payment("treat")
    yield (
        cy.forgives(bo, dollars(40), on=saturday, id=treat.id)
        .recorded_by(cy, at=instant("2026-09-05 12:00Z"))
        .focus_on(bo)
    )
    forgiven = (
        treat.has_kind(PaymentKind.FORGIVENESS),
        treat.has_applied_amount(dollars(40)),
        group.has_payment_count(1),
        group.has_payment_total(dollars(40), sender=bo, recipient=cy),
        cy.is_settled(),
        dev.can_collect(dollars(60)),
    )
    yield expect(
        *forgiven,
        ana.owes(dollars(40)),
        bo.owes(dollars(20)),
        group.suggests(
            suggested_payment(ana, dev, dollars(40)), suggested_payment(bo, dev, dollars(20))
        ),
    )

    yield season.correct(weights=equal_weights(ana, bo)).recorded_by(
        bo, at=instant("2026-09-05 16:00Z")
    )
    yield expect(
        rental.uses_definition(season),
        rental.has_shares({ana: dollars(20), bo: dollars(20)}),
        *forgiven,
        ana.owes(dollars(60)),
        bo.is_settled(),
        group.suggests(suggested_payment(ana, dev, dollars(60))),
    )


lee = member("Lee", id=3)


@scenario(id="payments.sixty_for_the_court", start=circle("Squash", members=(maya, jo, lee)))
def case_sixty_for_the_court() -> Steps:
    """Jo advances $20 beyond her own share. Lee still owes $40, now to two friends."""
    saturday = day("2026-10-03")
    yield maya.pays_for(
        "court", dollars(120), on=saturday, split=equal_weights(maya, jo, lee)
    ).recorded_by(maya, at=instant("2026-10-03 09:00Z"))
    yield expect(
        maya.can_collect(dollars(80)),
        jo.owes(dollars(40)),
        lee.owes(dollars(40)),
        group.suggests(
            suggested_payment(jo, maya, dollars(40)), suggested_payment(lee, maya, dollars(40))
        ),
    )

    yield (
        jo.pays(maya, dollars(60), on=saturday, id="cash")
        .recorded_by(maya, at=instant("2026-10-03 11:00Z"))
        .focus_on(jo)
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(dollars(60), sender=jo, recipient=maya),
        group.has_payment_count(0, sender=lee),
        maya.can_collect(dollars(20)),
        jo.can_collect(dollars(20)),
        lee.owes(dollars(40)),
        group.suggests(
            suggested_payment(lee, maya, dollars(20)), suggested_payment(lee, jo, dollars(20))
        ),
    )


thursday = day("2026-10-01")
ticket = Fixture(
    id="concert.ticket",
    title="Maya buys Jo a $40 ticket.",
    start=circle("Friends", members=(maya, jo, lee)),
    steps=(
        maya.pays_for("ticket", dollars(40), on=thursday, split={jo: 1}).recorded_by(
            maya, at=instant("2026-10-01 09:00Z")
        ),
    ),
)
cash_time = instant("2026-10-01 12:00Z")
parking = lee.pays_for(
    "parking", dollars(30), on=day("2026-10-02"), split=equal_weights(maya, jo, lee)
).recorded_by(lee, at=instant("2026-10-02 13:00Z"))
parking_cost = (
    expense("parking").has_shares({maya: dollars(10), jo: dollars(10), lee: dollars(10)}),
    lee.can_collect(dollars(20)),
    group.has_payment_count(1),
)


@scenario(id="payments.credit_covers_parking", start=ticket)
def case_credit_covers_parking() -> Steps:
    """Jo sends $50 for a $40 ticket. Her credit covers Friday's parking."""
    yield jo.pays(maya, dollars(50), on=thursday, id="cash").recorded_by(jo, at=cash_time)
    yield expect(
        jo.can_collect(dollars(10)),
        maya.owes(dollars(10)),
        group.suggests(suggested_payment(maya, jo, dollars(10))),
    )

    yield parking.focus_on(jo)
    yield expect(
        *parking_cost,
        payment("cash").has_applied_amount(dollars(50)),
        jo.is_settled(),
        maya.owes(dollars(20)),
        group.suggests(suggested_payment(maya, lee, dollars(20))),
    )


@scenario(id="payments.debt_carries_into_parking", start=ticket)
def case_debt_carries_into_parking() -> Steps:
    """Jo sends $30 for a $40 ticket. She owes Lee $20 after parking."""
    yield jo.pays(maya, dollars(30), on=thursday, id="cash").recorded_by(jo, at=cash_time)
    yield expect(
        jo.owes(dollars(10)),
        maya.can_collect(dollars(10)),
        group.suggests(suggested_payment(jo, maya, dollars(10))),
    )

    yield parking.focus_on(jo)
    yield expect(
        *parking_cost,
        payment("cash").has_applied_amount(dollars(30)),
        maya.is_settled(),
        jo.owes(dollars(20)),
        group.suggests(suggested_payment(jo, lee, dollars(20))),
    )
