"""An expense with a named split uses the definition in effect on its date.

If no definition applies, the error identifies the expense, the split, and the expense date.

Related design

- [Effective dates](../../design/splits.md#dates)
- [Named and one-off agreements](../../design/splits.md#agreements)
"""

from casebook import (
    Steps,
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
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya

ana, ben = member("Ana", id=1), member("Ben", id=2)
studio = circle("Studio", members=(ana, ben))
studio_costs = named_split("studio-costs")
may_terms, june_terms = studio_costs.definition("may"), studio_costs.definition("june")
may_expense, june_expense = expense("may-visit"), expense("june-visit")


@scenario(id="splits.backdated_bill_uses_effective_terms", start=studio)
def case_backdated_bill() -> Steps:
    """A May expense entered after a June expense still uses May's agreement."""
    yield may_terms.starts_on(day("2026-05-01"), weights={ana: 2, ben: 1}).recorded_by(
        ana, at=instant("2026-05-01 14:00Z")
    )
    yield june_terms.starts_on(day("2026-06-01"), weights=equal_weights(ana, ben)).recorded_by(
        ben, at=instant("2026-06-01 14:00Z")
    )
    yield ana.pays_for(
        june_expense.id, dollars(90), on=day("2026-06-01"), split=studio_costs
    ).recorded_by(ana, at=instant("2026-06-01 17:00Z"))
    yield ana.pays_for(
        may_expense.id, dollars(90), on=day("2026-05-31"), split=studio_costs
    ).recorded_by(ana, at=instant("2026-06-02 17:00Z"))

    yield expect(
        may_expense.uses_definition(may_terms),
        may_expense.has_shares({ana: dollars(60), ben: dollars(30)}),
        june_expense.uses_definition(june_terms),
        june_expense.has_shares({ana: dollars(45), ben: dollars(45)}),
        ben.owes(dollars(75)),
        ana.can_collect(dollars(75)),
        group.suggests(suggested_payment(ben, ana, dollars(75))),
    )


@scenario(
    id="splits.rejection_identifies_each_backdated_bill",
    start=circle("Home", members=(maya, jo)),
)
def case_no_definition_on_bill_date() -> Steps:
    """When rent terms start September 1, the error identifies each August 31 expense by ID."""
    rent = named_split("rent")
    yield (
        rent.definition("rent-september")
        .starts_on(day("2026-09-01"), weights={maya: 3, jo: 2})
        .recorded_by(maya, at=instant("2026-09-01 16:00Z"))
    )

    yield (
        maya.pays_for("cabin-32", dollars(100), on=day("2026-08-31"), split=rent)
        .recorded_by(maya, at=instant("2026-09-02 17:00Z"))
        .expect_rejection(
            because="Expense 'cabin-32' uses split 'rent', which has no definition on or before 2026-08-31."
        )
    )
    yield (
        maya.pays_for("cabin-33", dollars(100), on=day("2026-08-31"), split=rent)
        .recorded_by(maya, at=instant("2026-09-02 17:01Z"))
        .expect_rejection(
            because="Expense 'cabin-33' uses split 'rent', which has no definition on or before 2026-08-31."
        )
    )

    yield expect(group.has_edit_count(1))


@scenario(
    id="splits.late_terms_reprice_only_named_expenses",
    start=circle("Home", members=(maya, jo)),
)
def case_saturday_meals() -> Steps:
    """Saturday's Meals terms change breakfast. Lunch keeps its one-off agreement."""
    meals = named_split("meals")
    november_terms = meals.definition("november")
    halves = equal_weights(maya, jo)
    yield november_terms.starts_on(day("2026-11-01"), weights=halves).recorded_by(
        maya, at=instant("2026-11-01 09:00Z")
    )

    saturday = day("2026-11-07")
    noon = instant("2026-11-07 12:00Z")
    breakfast, lunch = expense("breakfast"), expense("lunch")
    yield maya.pays_for(breakfast.id, dollars(30), on=saturday, split=meals).recorded_by(
        maya, at=noon
    )
    yield maya.pays_for(lunch.id, dollars(30), on=saturday, split=halves).recorded_by(maya, at=noon)
    yield expect(
        breakfast.has_shares({maya: dollars(15), jo: dollars(15)}),
        lunch.has_shares({maya: dollars(15), jo: dollars(15)}),
    )

    saturday_terms = meals.definition("from-saturday")
    yield saturday_terms.starts_on(saturday, weights={jo: 1}).recorded_by(
        jo, at=instant("2026-11-07 18:00Z")
    )
    yield expect(
        breakfast.uses_definition(saturday_terms),
        breakfast.has_shares({jo: dollars(30)}),
        lunch.has_shares({maya: dollars(15), jo: dollars(15)}),
        jo.owes(dollars(45)),
        group.suggests(suggested_payment(jo, maya, dollars(45))),
    )


@scenario(
    id="splits.correct_the_existing_start_date",
    start=circle("Home", members=(maya, jo)),
)
def case_one_definition_per_start_date() -> Steps:
    """Changing Saturday's rent agreement means correcting the definition already there."""
    saturday = day("2026-11-07")
    evening = instant("2026-11-07 18:00Z")
    rent = named_split("rent")
    original = rent.definition("original")
    agreed = original.starts_on(saturday, weights={maya: 3, jo: 1}).recorded_by(
        maya, at=instant("2026-11-07 12:00Z")
    )
    yield agreed

    duplicate = rent.definition("another").starts_on(saturday, weights={jo: 1})
    yield duplicate.recorded_by(jo, at=evening).expect_rejection(
        because="Duplicate split and date in this circle."
    )
    yield expect(group.has_history(agreed))

    corrected = original.correct(weights={jo: 1}).recorded_by(jo, at=evening)
    yield corrected
    yield expect(group.has_history(agreed, corrected))

    rent_expense = expense("november-rent")
    yield maya.pays_for(rent_expense.id, dollars(80), on=saturday, split=rent).recorded_by(
        maya, at=evening
    )
    yield expect(
        rent_expense.uses_definition(original),
        jo.owes(dollars(80)),
    )

    # December has its own terms. November's date still belongs to the corrected definition.
    yield (
        rent.definition("december")
        .starts_on(day("2026-12-01"), weights=equal_weights(maya, jo))
        .recorded_by(maya, at=instant("2026-12-01 10:00Z"))
    )
    yield expect(jo.owes(dollars(80)))

    yield (
        rent.definition("november-copy")
        .starts_on(saturday, weights={maya: 3, jo: 1})
        .recorded_by(maya, at=instant("2026-12-01 10:05Z"))
        .expect_rejection(because="Duplicate split and date in this circle.")
    )
    yield expect(
        group.has_edit_count(4),
        rent_expense.uses_definition(original),
        rent_expense.has_shares({jo: dollars(80)}),
        jo.owes(dollars(80)),
        maya.can_collect(dollars(80)),
    )
