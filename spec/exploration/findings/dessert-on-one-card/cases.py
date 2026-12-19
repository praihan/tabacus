"""Compare two ways of approximating an itemized dinner with proportional splits."""

from casebook import (
    Fixture,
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
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
saturday = day("2026-12-12")
evening = instant("2026-12-12 20:00Z")
meal, dessert = expense("meal"), expense("dessert")
cards = {maya: dollars(48), jo: dollars(32)}
orders = {maya: dollars(50), jo: dollars(30)}
first = meal.charge(dollars(80), on=saturday, paid_by=cards, split={maya: 50, jo: 30}).recorded_by(
    jo, at=instant("2026-12-12 19:00Z")
)
dinner = Fixture(
    id="dinner.before_dessert",
    title="Weights of 50 and 30 reproduce what each diner ordered on the first $80.",
    start=circle("Dinner", members=(maya, jo)),
    steps=(first,),
)
opening = expect(
    meal.has_contributions(cards),
    meal.has_shares(orders),
    group.has_payment_count(0),
    group.suggests(transfer(maya, jo, dollars(2))),
)


@scenario(id="dinner.change_total", start=dinner)
def case_change_total() -> Steps:
    """Updating the charge and both card amounts makes Jo owe Maya $1."""
    yield opening
    revised = {maya: dollars(56), jo: dollars(32)}
    correction = meal.correct_charge(dollars(88), paid_by=revised).recorded_by(maya, at=evening)
    yield correction.focus_on(jo, note="Maya ordered the missing $8 dessert and paid for it.")
    yield expect(
        group.has_history(first, correction),
        meal.has_contributions(revised),
        meal.has_shares({maya: dollars(55), jo: dollars(33)}),
        maya.can_collect(dollars(1)),
        jo.owes(dollars(1)),
        group.has_payment_count(0),
        group.suggests(transfer(jo, maya, dollars(1))),
    )


@scenario(id="dinner.separate_dessert", start=dinner)
def case_separate_dessert() -> Steps:
    """Recording the same $8 as Maya's own expense keeps the $2 due to Jo."""
    yield opening
    extra = maya.pays_for(dessert.id, dollars(8), on=saturday, split={maya: 1}).recorded_by(
        maya, at=evening
    )
    yield extra.focus_on(jo, note="The two entries together represent one restaurant check.")
    yield expect(
        group.has_history(first, extra),
        meal.has_contributions(cards),
        meal.has_shares(orders),
        dessert.has_contributions({maya: dollars(8)}),
        dessert.has_shares({maya: dollars(8)}),
        maya.owes(dollars(2)),
        jo.can_collect(dollars(2)),
        group.has_payment_count(0),
        group.suggests(transfer(maya, jo, dollars(2))),
    )
