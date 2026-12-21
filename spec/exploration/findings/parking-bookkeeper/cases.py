"""Who can record and fix another pair's parking bill?"""

from casebook import (
    Member,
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
    named_split,
    payment,
    scenario,
    transfer,
)

maya, jo, lee = member("Maya", id=1), member("Jo", id=2), member("Lee", id=3)
house = circle("House", members=(maya, jo, lee))
pair = circle("House", members=(maya, jo))
sept = day("2026-09-01")
recorded = instant("2026-09-03 18:00Z")
parking = named_split("parking")
terms = parking.definition("september")
space = expense("space")
paid = payment("parking-money")
equal = terms.starts_on(sept, weights=equal_shares(maya, jo))
charge = maya.pays_for(space.id, dollars(400), on=sept, split=parking)
cash = jo.pays(maya, dollars(225), on=sept, id=paid.id)
price = space.correct_charge(dollars(600)).recorded_by(lee, at=recorded)
usage = terms.correct_to({maya: 5, jo: 3}).recorded_by(lee, at=recorded)
outside = "The editor must belong to the circle."


def initial(recorder: Member) -> Steps:
    """The real payment exceeds Jo's original half by $25."""
    for draft in (equal, charge, cash):
        yield draft.recorded_by(recorder, at=recorded)
    yield expect(
        space.has_contributions({maya: dollars(400)}),
        space.uses_definition(terms),
        space.has_shares({maya: dollars(200), jo: dollars(200)}),
        paid.was_recorded_by(recorder, at=recorded),
        group.has_payment_count(1),
        group.has_payment_total(dollars(225), sender=jo, recipient=maya),
        group.suggests(transfer(maya, jo, dollars(25))),
        group.has_history(*(d.recorded_by(recorder, at=recorded) for d in (equal, charge, cash))),
    )


def fix(recorder: Member) -> Steps:
    """Lee can correct the charge and the split without paying or owing anything."""
    yield expect(lee.is_settled())
    yield price
    yield expect(
        space.has_contributions({maya: dollars(600)}),
        space.has_shares({maya: dollars(300), jo: dollars(300)}),
        lee.is_settled(),
        jo.owes(dollars(75)),
        group.suggests(transfer(jo, maya, dollars(75))),
    )
    yield usage.focus_on(jo)
    yield expect(
        space.uses_definition(terms),
        space.has_shares({maya: dollars(375), jo: dollars(225)}),
        group.has_payment_count(1),
        group.has_payment_total(dollars(225), sender=jo, recipient=maya),
        group.has_payment_count(0, sender=lee),
        group.has_payment_count(0, recipient=lee),
        group.everyone_is_settled(),
        group.suggests(),
        group.has_history(
            *(d.recorded_by(recorder, at=recorded) for d in (equal, charge, cash)), price, usage
        ),
    )


@scenario(id="parking.member", start=house)
def case_member() -> Steps:
    """Maya enters the bill and payment. Lee can make both corrections."""
    yield from initial(maya)
    yield from fix(maya)


@scenario(id="parking.outside", start=pair)
def case_outside() -> Steps:
    """Lee is outside this Circle. Both corrections are rejected."""
    yield from initial(maya)
    yield price.expect_rejection(because=outside)
    yield usage.expect_rejection(because=outside).focus_on(jo)
    yield expect(
        space.has_contributions({maya: dollars(400)}),
        space.has_shares({maya: dollars(200), jo: dollars(200)}),
        group.has_payment_count(1),
        group.has_payment_total(dollars(225), sender=jo, recipient=maya),
        jo.can_collect(dollars(25)),
        group.suggests(transfer(maya, jo, dollars(25))),
        group.has_history(*(d.recorded_by(maya, at=recorded) for d in (equal, charge, cash))),
    )


@scenario(id="parking.member_enters", start=house)
def case_enters() -> Steps:
    """Lee enters all five records. Maya and Jo still settle."""
    yield from initial(lee)
    yield from fix(lee)


@scenario(id="parking.outside_enters", start=pair)
def case_blocked() -> Steps:
    """Lee cannot open the agreement, charge the bill or enter the real transfer from outside."""
    yield equal.recorded_by(lee, at=recorded).expect_rejection(because=outside)
    start = equal.recorded_by(maya, at=recorded)
    yield start
    yield charge.recorded_by(lee, at=recorded).expect_rejection(because=outside).focus_on(jo)
    yield cash.recorded_by(lee, at=recorded).expect_rejection(because=outside)
    yield expect(
        group.has_history(start),
        group.has_payment_count(0),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="parking.agreement_first", start=house)
def case_agreement_first() -> Steps:
    """Lee fixes the split first. The price correction must use those new terms."""
    yield from initial(maya)
    yield usage
    yield expect(
        space.has_shares({maya: dollars(250), jo: dollars(150)}),
        jo.can_collect(dollars(75)),
        lee.is_settled(),
        group.suggests(transfer(maya, jo, dollars(75))),
    )
    yield price.focus_on(jo)
    yield expect(
        space.has_contributions({maya: dollars(600)}),
        space.uses_definition(terms),
        space.has_shares({maya: dollars(375), jo: dollars(225)}),
        group.has_payment_count(1),
        group.has_payment_total(dollars(225), sender=jo, recipient=maya),
        group.everyone_is_settled(),
        group.suggests(),
        group.has_history(
            *(d.recorded_by(maya, at=recorded) for d in (equal, charge, cash)), usage, price
        ),
    )


@scenario(id="parking.second_payment", start=house)
def case_second_payment() -> Steps:
    """Jo's $200 and $25 settle the $225 share Lee has just corrected.

    Lee changes the charge from $400 to $600 and replaces halves with
    five days for Maya and three for Jo. Both changes must still apply
    when Jo records her second payment.
    """
    agreement = equal.recorded_by(maya, at=recorded)
    receipt = charge.recorded_by(maya, at=recorded)
    first = jo.pays(maya, dollars(200), on=sept, id=paid.id).recorded_by(maya, at=recorded)
    yield agreement
    yield receipt
    yield first
    yield expect(group.everyone_is_settled(), group.suggests())
    yield price
    yield expect(
        space.has_shares({maya: dollars(300), jo: dollars(300)}),
        jo.owes(dollars(100)),
        group.suggests(transfer(jo, maya, dollars(100))),
    )
    yield usage
    current = (
        space.has_contributions({maya: dollars(600)}),
        space.uses_definition(terms),
        space.has_shares({maya: dollars(375), jo: dollars(225)}),
        paid.has_amount(dollars(200)),
        lee.is_settled(),
    )
    yield expect(
        *current,
        jo.owes(dollars(25)),
        maya.can_collect(dollars(25)),
        group.suggests(transfer(jo, maya, dollars(25))),
    )

    top_up = jo.pays(maya, dollars(25), on=day("2026-09-03"), id="top-up").recorded_by(
        jo, at=instant("2026-09-03 18:10Z")
    )
    yield top_up.focus_on(jo)
    yield expect(
        *current,
        group.has_history(agreement, receipt, first, price, usage, top_up),
        group.has_payment_count(2),
        group.has_payment_total(dollars(225), sender=jo, recipient=maya),
        group.everyone_is_settled(),
        group.suggests(),
    )
