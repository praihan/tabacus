"""A sole contributor covers the revised cost automatically.

When several members contribute, their amounts must add up to the new cost.
Proportional shares recalculate automatically. Members must revise exact shares
to cover the new cost.

Related design

- [Expense corrections](../../design/expenses.md#corrections)
- [Proportional and exact shares](../../design/splits.md#methods)
- [Changing a named split](../../design/splits.md#changes)
- [Rounding proportional shares](../../design/splits.md#rounding)
- [Reopening settled balances](../../design/balances.md#corrections)
"""

from casebook import (
    Steps,
    cents,
    circle,
    day,
    dollars,
    equal_weights,
    exact_shares,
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

leo = member("Leo", id=3)


@scenario(
    id="expenses.charge_corrections.sole_payer_covers_increase",
    start=circle("Home", members=(maya, jo)),
)
def case_sole_payer_covers_increase() -> Steps:
    """A sole payer automatically covers a charge increase."""
    lunch = expense("lunch")
    yield maya.pays_for(
        lunch.id, dollars(10), on=day("2026-09-12"), split=equal_weights(maya, jo)
    ).recorded_by(maya, at=instant("2026-09-12 12:00Z"))
    yield expect(jo.owes(dollars(5)))

    yield lunch.correct(dollars(20)).recorded_by(jo, at=instant("2026-09-13 09:00Z"))
    yield expect(
        lunch.has_shares({maya: dollars(10), jo: dollars(10)}),
        maya.can_collect(dollars(10)),
        jo.owes(dollars(10)),
        group.suggests(suggested_payment(jo, maya, dollars(10))),
    )


@scenario(
    id="expenses.charge_corrections.multiple_payers_must_cover_increase",
    start=circle("Parking", members=(jo, maya, leo)),
)
def case_multiple_payers_must_cover_increase() -> Steps:
    """When several people pay for an expense, their amounts must add up to the revised charge.

    Jo paid $60 and Maya paid $20. Changing only the charge to $90 is rejected.
    Changing Jo's amount to $70 in the same edit succeeds.
    """
    parking = expense("parking")
    original = parking.costs(
        dollars(80),
        on=day("2026-09-12"),
        contributions={jo: dollars(60), maya: dollars(20)},
        split=equal_weights(maya, leo),
    ).recorded_by(jo, at=instant("2026-09-12 18:00Z"))
    yield original

    yield expect(parking.has_shares({maya: dollars(40), leo: dollars(40)}))

    incomplete = parking.correct(dollars(90)).recorded_by(maya, at=instant("2026-09-13 10:00Z"))
    yield incomplete.expect_rejection(
        because="Contributions total 8000 cents. The final cost is 9000 cents."
    )
    yield expect(
        group.has_history(original),
        parking.has_contributions({jo: dollars(60), maya: dollars(20)}),
        parking.has_shares({maya: dollars(40), leo: dollars(40)}),
    )

    correction = parking.correct(
        final_cost=dollars(90), contributions={jo: dollars(70), maya: dollars(20)}
    ).recorded_by(maya, at=instant("2026-09-13 10:05Z"))
    yield correction

    yield expect(
        parking.has_contributions({jo: dollars(70), maya: dollars(20)}),
        parking.has_shares({maya: dollars(45), leo: dollars(45)}),
        jo.can_collect(dollars(70)),
        maya.owes(dollars(25)),
        leo.owes(dollars(45)),
        group.has_history(original, correction),
    )


@scenario(id="expenses.hotel_extras", start=circle("Hotel", members=(maya, jo)))
def case_hotel_extras() -> Steps:
    """Maya owes Jo $40 for her massage after they settled the room.

    They agree to pay $100 each for the room and cover their own extras.
    At checkout the hotel charges $40 to each card for Maya's $80 massage.
    """
    hotel = expense("hotel")
    checkout = day("2026-11-01")
    cards = {maya: dollars(150), jo: dollars(50)}
    shares = {maya: dollars(100), jo: dollars(100)}
    room = hotel.costs(
        dollars(200), on=checkout, contributions=cards, split=exact_shares(shares)
    ).recorded_by(maya, at=instant("2026-11-01 08:00Z"))
    yield room
    yield expect(hotel.has_shares(shares), group.suggests(suggested_payment(jo, maya, dollars(50))))

    paid = jo.pays(maya, dollars(50), on=checkout, id="room").recorded_by(
        jo, at=instant("2026-11-01 08:05Z")
    )
    yield paid
    yield expect(group.everyone_is_settled(), group.suggests())

    final_cards = {maya: dollars(190), jo: dollars(90)}
    incomplete = hotel.correct(final_cost=dollars(280), contributions=final_cards).recorded_by(
        jo, at=instant("2026-11-01 09:55Z")
    )
    yield incomplete.expect_rejection(
        because="Exact shares total 20000 cents. The final cost is 28000 cents."
    )
    yield expect(
        group.has_history(room, paid),
        hotel.has_contributions(cards),
        hotel.has_shares(shares),
        group.everyone_is_settled(),
    )

    revised = {maya: dollars(180), jo: dollars(100)}
    updated = hotel.correct(
        final_cost=dollars(280), contributions=final_cards, split=exact_shares(revised)
    ).recorded_by(jo, at=instant("2026-11-01 10:00Z"))
    yield updated.focus_on(jo)
    yield expect(
        group.has_history(room, paid, updated),
        hotel.has_contributions(final_cards),
        hotel.has_shares(revised),
        payment("room").has_applied_amount(dollars(50)),
        maya.owes(dollars(40)),
        jo.can_collect(dollars(40)),
        group.suggests(suggested_payment(maya, jo, dollars(40))),
    )


@scenario(id="expenses.swimming_deposit", start=circle("Swimming", members=(maya, jo)))
def case_swimming_deposit() -> Steps:
    """The full invoice leaves both families settled until Maya counts the swimming places.

    Each family pays a $100 deposit and another $200 to the school.
    Jo records the full price before Maya corrects the agreement to
    cover three places for her children and one for Jo's.
    """
    lessons = named_split("lessons")
    autumn = lessons.definition("autumn")
    fees = expense("swimming")
    agreed = autumn.starts_on(day("2026-09-01"), weights=equal_weights(maya, jo)).recorded_by(
        maya, at=instant("2026-09-01 09:00Z")
    )
    yield agreed
    deposit = {maya: dollars(100), jo: dollars(100)}
    reserved = fees.costs(
        dollars(200), on=day("2026-09-15"), contributions=deposit, split=lessons
    ).recorded_by(jo, at=instant("2026-09-15 09:00Z"))
    yield reserved
    yield expect(
        fees.has_contributions(deposit),
        fees.has_shares(deposit),
        group.everyone_is_settled(),
        group.suggests(),
    )

    at_desk = instant("2026-09-22 12:00Z")
    invoice = {maya: dollars(300), jo: dollars(300)}
    price = fees.correct(final_cost=dollars(600), contributions=invoice).recorded_by(jo, at=at_desk)
    yield price.focus_on(jo)
    yield expect(
        fees.has_contributions(invoice),
        fees.has_shares(invoice),
        group.has_history(agreed, reserved, price),
        group.everyone_is_settled(),
        group.suggests(),
    )

    places = autumn.correct(weights={maya: 3, jo: 1}).recorded_by(maya, at=at_desk)
    yield places
    yield expect(
        group.has_history(agreed, reserved, price, places),
        fees.uses_definition(autumn),
        fees.has_contributions(invoice),
        fees.has_shares({maya: dollars(450), jo: dollars(150)}),
        group.has_payment_count(0),
        jo.can_collect(dollars(150)),
        maya.owes(dollars(150)),
        group.suggests(suggested_payment(maya, jo, dollars(150))),
    )


@scenario(id="expenses.lower_charge_after_settlement", start=circle("Home", members=(maya, jo)))
def case_receipt_was_sixteen() -> Steps:
    """Correcting a $24 typo to $16 leaves Maya owing Jo $4."""
    saturday = day("2026-11-07")
    noon = instant("2026-11-07 12:00Z")
    lunch = expense("lunch")
    lunch_payment = payment("lunch-payment")
    yield maya.pays_for(
        lunch.id, dollars(24), on=saturday, split=equal_weights(maya, jo)
    ).recorded_by(maya, at=noon)
    yield jo.pays(maya, dollars(12), on=saturday, id=lunch_payment.id).recorded_by(jo, at=noon)
    yield expect(group.everyone_is_settled())

    yield lunch.correct(dollars(16)).recorded_by(jo, at=instant("2026-11-07 18:00Z"))
    yield expect(
        lunch.has_shares({maya: dollars(8), jo: dollars(8)}),
        lunch_payment.has_applied_amount(dollars(12)),
        group.suggests(suggested_payment(maya, jo, dollars(4))),
    )


@scenario(
    id="expenses.charge_corrections.higher_bill_smaller_share",
    start=circle("Household", members=(maya, jo, leo)),
)
def case_higher_bill_smaller_share() -> Steps:
    """Raising the grocery bill by one cent leaves Leo a penny to collect from Jo.

    At $70.03 Leo has the largest fractional remainder and gets the one
    leftover cent. At $70.04 Maya and Jo have the largest remainders
    and get one cent each. Leo's original payment still counts.
    """
    friday = day("2026-12-11")
    groceries = expense("groceries")
    jo_paid = payment("jo-paid")
    leo_paid = payment("leo-paid")
    yield maya.pays_for(
        groceries.id, cents(7_003), on=friday, split={maya: 3, jo: 3, leo: 1}
    ).recorded_by(maya, at=instant("2026-12-11 14:00Z"))
    yield jo.pays(maya, cents(3_001), on=friday, id=jo_paid.id).recorded_by(
        jo, at=instant("2026-12-11 15:00Z")
    )
    yield leo.pays(maya, cents(1_001), on=friday, id=leo_paid.id).recorded_by(
        leo, at=instant("2026-12-11 15:05Z")
    )
    yield expect(
        groceries.has_shares({maya: cents(3_001), jo: cents(3_001), leo: cents(1_001)}),
        group.everyone_is_settled(),
        group.suggests(),
    )

    yield (
        groceries.correct(cents(7_004))
        .recorded_by(maya, at=instant("2026-12-12 10:00Z"))
        .focus_on(leo)
    )
    yield expect(
        jo_paid.has_applied_amount(cents(3_001)),
        leo_paid.has_applied_amount(cents(1_001)),
        groceries.has_contributions({maya: cents(7_004)}),
        groceries.has_shares({maya: cents(3_002), jo: cents(3_002), leo: cents(1_000)}),
        maya.is_settled(),
        jo.owes(cents(1)),
        leo.can_collect(cents(1)),
        group.suggests(suggested_payment(jo, leo, cents(1))),
    )


@scenario(
    id="expenses.outsider_cannot_take_over_a_charge",
    start=circle("Home", members=(maya, jo)),
)
def case_outsider_in_payer_correction() -> Steps:
    """Crediting Leo, who is outside Home, leaves the original $40 expense intact."""
    parking = expense("parking")
    original = maya.pays_for(
        parking.id, dollars(40), on=day("2026-11-07"), split={jo: 1}
    ).recorded_by(maya, at=instant("2026-11-07 12:00Z"))
    yield original

    revised = parking.correct(
        final_cost=dollars(50), contributions={maya: dollars(40), leo: dollars(10)}
    )
    yield revised.recorded_by(jo, at=instant("2026-11-07 18:00Z")).expect_rejection(
        because="Every contributor must belong to the circle."
    )
    yield expect(
        group.has_history(original),
        parking.has_contributions({maya: dollars(40)}),
        parking.has_shares({jo: dollars(40)}),
        group.suggests(suggested_payment(jo, maya, dollars(40))),
    )


@scenario(
    id="expenses.charge_corrections.unequal_one_off_weights",
    start=circle("Home", members=(maya, jo)),
)
def case_one_quarter_and_three_quarters() -> Steps:
    """Jo's quarter share rises from $5 to $6 when the expense goes from $20 to $24."""
    supplies = expense("supplies")
    yield maya.pays_for(
        supplies.id, dollars(20), on=day("2026-11-07"), split={jo: 1, maya: 3}
    ).recorded_by(maya, at=instant("2026-11-07 12:00Z"))
    yield expect(supplies.has_shares({jo: dollars(5), maya: dollars(15)}))

    yield supplies.correct(dollars(24)).recorded_by(maya, at=instant("2026-11-07 18:00Z"))
    yield expect(
        supplies.has_shares({jo: dollars(6), maya: dollars(18)}),
        jo.owes(dollars(6)),
    )
