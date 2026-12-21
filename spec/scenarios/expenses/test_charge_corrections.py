"""A sole payer covers the revised charge automatically.

When several people paid the merchant, their amounts must add up to the new charge.
Tabacus rounds the revised shares using the original proportions.

Related design

- [Expense corrections](../../design/expenses.md#corrections)
- [Rounding proportional shares](../../design/splits.md#rounding)
- [Reopening settled balances](../../design/balances.md#corrections)
"""

from casebook import (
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
    payment,
    scenario,
    transfer,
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
        lunch.id, dollars(10), on=day("2026-09-12"), split=equal_shares(maya, jo)
    ).recorded_by(maya, at=instant("2026-09-12 12:00Z"))
    yield expect(jo.owes(dollars(5)))

    yield lunch.correct_charge(dollars(20)).recorded_by(jo, at=instant("2026-09-13 09:00Z"))
    yield expect(
        lunch.has_shares({maya: dollars(10), jo: dollars(10)}),
        maya.can_collect(dollars(10)),
        jo.owes(dollars(10)),
        group.suggests(transfer(jo, maya, dollars(10))),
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
    original = parking.charge(
        dollars(80),
        on=day("2026-09-12"),
        paid_by={jo: dollars(60), maya: dollars(20)},
        split=equal_shares(maya, leo),
    ).recorded_by(jo, at=instant("2026-09-12 18:00Z"))
    yield original

    yield expect(parking.has_shares({maya: dollars(40), leo: dollars(40)}))

    incomplete = parking.correct_charge(dollars(90)).recorded_by(
        maya, at=instant("2026-09-13 10:00Z")
    )
    yield incomplete.expect_rejection(
        because="Payer amounts total 8000 cents. The expense charge is 9000 cents."
    )
    yield expect(
        group.has_history(original),
        parking.has_contributions({jo: dollars(60), maya: dollars(20)}),
        parking.has_shares({maya: dollars(40), leo: dollars(40)}),
    )

    correction = parking.correct_charge(
        dollars(90), paid_by={jo: dollars(70), maya: dollars(20)}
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


@scenario(id="expenses.lower_charge_after_settlement", start=circle("Home", members=(maya, jo)))
def case_receipt_was_sixteen() -> Steps:
    """Correcting a $24 typo to $16 leaves Maya owing Jo $4."""
    saturday = day("2026-11-07")
    noon = instant("2026-11-07 12:00Z")
    lunch = expense("lunch")
    lunch_payment = payment("lunch-payment")
    yield maya.pays_for(
        lunch.id, dollars(24), on=saturday, split=equal_shares(maya, jo)
    ).recorded_by(maya, at=noon)
    yield jo.pays(maya, dollars(12), on=saturday, id=lunch_payment.id).recorded_by(jo, at=noon)
    yield expect(group.everyone_is_settled())

    yield lunch.correct_charge(dollars(16)).recorded_by(jo, at=instant("2026-11-07 18:00Z"))
    yield expect(
        lunch.has_shares({maya: dollars(8), jo: dollars(8)}),
        lunch_payment.has_amount(dollars(12)),
        group.suggests(transfer(maya, jo, dollars(4))),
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
        groceries.correct_charge(cents(7_004))
        .recorded_by(maya, at=instant("2026-12-12 10:00Z"))
        .focus_on(leo)
    )
    yield expect(
        jo_paid.has_amount(cents(3_001)),
        leo_paid.has_amount(cents(1_001)),
        groceries.has_contributions({maya: cents(7_004)}),
        groceries.has_shares({maya: cents(3_002), jo: cents(3_002), leo: cents(1_000)}),
        maya.is_settled(),
        jo.owes(cents(1)),
        leo.can_collect(cents(1)),
        group.suggests(transfer(jo, leo, cents(1))),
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

    revised = parking.correct_charge(dollars(50), paid_by={maya: dollars(40), leo: dollars(10)})
    yield revised.recorded_by(jo, at=instant("2026-11-07 18:00Z")).expect_rejection(
        because="The payer must belong to the circle."
    )
    yield expect(
        group.has_history(original),
        parking.has_contributions({maya: dollars(40)}),
        parking.has_shares({jo: dollars(40)}),
        group.suggests(transfer(jo, maya, dollars(40))),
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

    yield supplies.correct_charge(dollars(24)).recorded_by(maya, at=instant("2026-11-07 18:00Z"))
    yield expect(
        supplies.has_shares({jo: dollars(6), maya: dollars(18)}),
        jo.owes(dollars(6)),
    )
