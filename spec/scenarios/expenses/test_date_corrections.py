"""Moving an expense changes which dated agreement applies to that expense.

Related design

- [Changing the expense date](../../design/expenses.md#changing-the-expense-date)
- [Effective dates](../../design/splits.md#dates)
- [Recorded payments after corrections](../../design/ledger.md#edits)
- [Debt forgiveness](../../design/payments.md#debt-forgiveness)
"""

from casebook import (
    Fixture,
    PaymentKind,
    Steps,
    circle,
    day,
    dollars,
    equal_weights,
    exact_shares,
    expect,
    expense,
    group,
    instant,
    named_split,
    payment,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import (
    rent,
    september_rent_agreed,
    september_rent_terms,
)


@scenario(id="expenses.move_one_off_dinner", start=circle("Weekend", members=(maya, jo)))
def case_move_one_off_dinner() -> Steps:
    """Moving dinner from Friday to Saturday leaves Jo owing Maya $20."""
    dinner = expense("dinner")
    friday, saturday = day("2026-10-02"), day("2026-10-03")
    cards = {maya: dollars(75), jo: dollars(15)}
    shares = {maya: dollars(55), jo: dollars(35)}
    receipt = dinner.costs(
        dollars(90), on=friday, contributions=cards, split=exact_shares(shares)
    ).recorded_by(maya, at=instant("2026-10-04 10:00Z"))
    yield receipt
    unchanged = expect(
        dinner.has_contributions(cards),
        dinner.has_shares(shares),
        jo.owes(dollars(20)),
        maya.can_collect(dollars(20)),
    )
    yield expect(dinner.is_dated(friday))
    yield unchanged

    move = dinner.correct(on=saturday).recorded_by(jo, at=instant("2026-10-05 12:00Z"))
    yield move.focus_on(jo)
    yield expect(dinner.is_dated(saturday), group.has_history(receipt, move))
    yield unchanged


apartment = expense("apartment")
september, october = day("2026-09-30"), day("2026-10-01")
october_terms = rent.definition("rent-october")
bill = maya.pays_for(apartment.id, dollars(1_000), on=september, split=rent).recorded_by(
    maya, at=instant("2026-09-30 09:00Z")
)
rent_due = Fixture(
    id="rent.month_end",
    title="Maya enters $1,000 of rent on September 30. Jo owes 40%.",
    start=september_rent_agreed,
    steps=(bill,),
)
original_rent = expect(
    apartment.is_dated(september),
    apartment.uses_definition(september_rent_terms),
    apartment.has_shares({maya: dollars(600), jo: dollars(400)}),
    jo.owes(dollars(400)),
)


@scenario(id="expenses.move_between_matching_agreements", start=rent_due)
def case_move_between_matching_agreements() -> Steps:
    """October initially repeats September's 60/40 split. Only October's later correction applies."""
    yield october_terms.starts_on(october, weights={maya: 3, jo: 2}).recorded_by(
        jo, at=instant("2026-10-01 09:00Z")
    )
    yield original_rent
    yield apartment.correct(on=october).recorded_by(maya, at=instant("2026-10-02 10:00Z"))
    yield expect(
        apartment.is_dated(october),
        apartment.uses_definition(october_terms),
        apartment.has_shares({maya: dollars(600), jo: dollars(400)}),
        jo.owes(dollars(400)),
    )

    yield (
        october_terms.correct(weights=equal_weights(maya, jo))
        .recorded_by(jo, at=instant("2026-10-02 11:00Z"))
        .focus_on(jo)
    )
    yield expect(
        apartment.has_shares({maya: dollars(500), jo: dollars(500)}),
        jo.owes(dollars(500)),
    )


@scenario(id="expenses.move_settled_rent", start=rent_due)
def case_move_settled_rent() -> Steps:
    """Moving paid rent to October 1 leaves Jo owing another $100.

    The garage belongs in September. Each member already paid their share of it.
    """
    garage = expense("garage")
    cards = {maya: dollars(60), jo: dollars(40)}
    yield garage.costs(dollars(100), on=september, contributions=cards, split=rent).recorded_by(
        maya, at=instant("2026-09-30 10:00Z")
    )
    yield original_rent
    yield jo.pays(maya, dollars(400), on=september, id="paid").recorded_by(
        jo, at=instant("2026-09-30 11:00Z")
    )
    yield october_terms.starts_on(october, weights=equal_weights(maya, jo)).recorded_by(
        jo, at=instant("2026-10-01 09:00Z")
    )
    yield expect(group.everyone_is_settled(), group.suggests())

    yield (
        apartment.correct(on=october)
        .recorded_by(maya, at=instant("2026-10-02 10:00Z"))
        .focus_on(jo)
    )
    yield expect(
        apartment.is_dated(october),
        apartment.uses_definition(october_terms),
        apartment.has_shares({maya: dollars(500), jo: dollars(500)}),
        garage.is_dated(september),
        garage.uses_definition(september_rent_terms),
        garage.has_shares(cards),
        payment("paid").has_applied_amount(dollars(400)),
        jo.owes(dollars(100)),
        maya.can_collect(dollars(100)),
        group.suggests(suggested_payment(jo, maya, dollars(100))),
    )


august = day("2026-08-31")


@scenario(id="expenses.move_before_first_agreement", start=rent_due)
def case_move_before_first_agreement() -> Steps:
    """Moving rent to August fails because the first agreement starts in September."""
    yield original_rent
    yield (
        apartment.correct(on=august)
        .recorded_by(jo, at=instant("2026-10-01 12:00Z"))
        .expect_rejection(
            because="Expense 'apartment' uses split 'rent', which has no definition on or before 2026-08-31."
        )
        .focus_on(jo)
    )
    yield original_rent
    yield expect(group.has_history(*september_rent_agreed.steps, bill))


@scenario(id="expenses.move_and_replace_split", start=rent_due)
def case_move_and_replace_split() -> Steps:
    """Jo can move rent to August by choosing a one-off split in the same edit."""
    yield original_rent
    move = apartment.correct(on=august, split=equal_weights(maya, jo)).recorded_by(
        jo, at=instant("2026-10-01 12:00Z")
    )
    yield move.focus_on(jo)
    yield expect(
        group.has_history(*september_rent_agreed.steps, bill, move),
        apartment.is_dated(august),
        apartment.has_contributions({maya: dollars(1_000)}),
        apartment.has_shares({maya: dollars(500), jo: dollars(500)}),
        jo.owes(dollars(500)),
    )


@scenario(id="expenses.move_after_forgiveness", start=circle("Weekend", members=(maya, jo)))
def case_move_after_forgiveness() -> Steps:
    """Maya forgave $50. Moving the dinner to Saturday leaves Jo with $10 to collect."""
    meals = named_split("meals")
    friday, saturday = day("2026-10-02"), day("2026-10-03")
    dinner = expense("dinner")
    gift = payment("gift")
    yield (
        meals.definition("friday")
        .starts_on(friday, weights=equal_weights(maya, jo))
        .recorded_by(maya, at=instant("2026-10-02 10:00Z"))
    )
    yield (
        meals.definition("saturday")
        .starts_on(saturday, weights={maya: 3, jo: 2})
        .recorded_by(maya, at=instant("2026-10-02 10:05Z"))
    )
    yield maya.pays_for(dinner.id, dollars(100), on=friday, split=meals).recorded_by(
        maya, at=instant("2026-10-02 18:00Z")
    )
    yield expect(jo.owes(dollars(50)))
    yield maya.forgives(jo, dollars(50), on=friday, id=gift.id).recorded_by(
        maya, at=instant("2026-10-02 19:00Z")
    )
    yield expect(group.everyone_is_settled())

    yield dinner.correct(on=saturday).recorded_by(jo, at=instant("2026-10-04 09:00Z")).focus_on(jo)
    yield expect(
        dinner.is_dated(saturday),
        dinner.has_shares({maya: dollars(60), jo: dollars(40)}),
        gift.is_dated(friday),
        gift.has_kind(PaymentKind.FORGIVENESS),
        gift.has_applied_amount(dollars(50)),
        maya.owes(dollars(10)),
        jo.can_collect(dollars(10)),
        group.suggests(suggested_payment(maya, jo, dollars(10))),
    )
