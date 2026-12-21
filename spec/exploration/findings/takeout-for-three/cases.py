"""A one-off charge needs valid payers, participants and share weights.

Related design

- [Circle membership](../../../design/groups.md#membership)
- [Expense payers](../../../design/expenses.md#recording)
- [One-off splits](../../../design/splits.md#agreements)
- [Share weights](../../../design/splits.md#methods)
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
    scenario,
    transfer,
)

maya, jo, lee = member("Maya", id=1), member("Jo", id=2), member("Lee", id=3)
sam = member("Sam", id=4)


@scenario(id="expenses.takeout_for_three", start=circle("Home", members=(maya, jo, lee)))
def case_takeout_for_three() -> Steps:
    """Lee cannot list Sam as a payer or participant on a $60 order.

    Maya paid $40 and Jo paid $20. Lee records the receipt for their
    three meals. Sam is outside Home.
    """
    dinner = expense("takeout")
    sunday = day("2026-10-11")
    cards = {maya: dollars(40), jo: dollars(20)}
    diners = equal_shares(maya, jo, lee)
    empty = expect(group.has_history(), group.everyone_is_settled(), group.suggests())

    yield (
        dinner.charge(
            dollars(60), on=sunday, paid_by={maya: dollars(40), sam: dollars(20)}, split=diners
        )
        .recorded_by(lee, at=instant("2026-10-11 19:00Z"))
        .expect_rejection(because="The payer must belong to the circle.")
    )
    yield empty
    yield (
        dinner.charge(dollars(60), on=sunday, paid_by=cards, split=equal_shares(maya, jo, sam))
        .recorded_by(lee, at=instant("2026-10-11 19:01Z"))
        .expect_rejection(because="Every split participant must belong to the circle.")
        .focus_on(jo, note="Dropping Sam would split the bill between just Maya and Jo.")
    )
    yield empty

    receipt = dinner.charge(dollars(60), on=sunday, paid_by=cards, split=diners).recorded_by(
        lee, at=instant("2026-10-11 19:02Z")
    )
    yield receipt
    yield expect(
        group.has_history(receipt),
        dinner.has_contributions(cards),
        dinner.has_shares({maya: dollars(20), jo: dollars(20), lee: dollars(20)}),
        maya.can_collect(dollars(20)),
        jo.is_settled(),
        lee.owes(dollars(20)),
        group.suggests(transfer(lee, maya, dollars(20))),
    )


@scenario(id="expenses.meal_counts", start=circle("Home", members=(maya, jo, lee)))
def case_meal_counts() -> Steps:
    """Jo paid for two meals. Lee owes Maya for the other four.

    Lee records six $10 meals for two households. Maya paid $40 on
    Lee's behalf. Jo put her own $20 on a second card.
    """
    order = expense("six-meals")
    sunday = day("2026-10-11")
    cards = {maya: dollars(40), jo: dollars(20)}
    empty = expect(group.has_history(), group.everyone_is_settled(), group.suggests())

    yield (
        order.charge(dollars(60), on=sunday, paid_by=cards, split={jo: 2, lee: 0})
        .recorded_by(lee, at=instant("2026-10-11 19:00Z"))
        .expect_rejection(because="A share weight must be a positive whole number.")
        .focus_on(jo, note="Skipping Lee would leave Jo owing Maya another $40.")
    )
    yield empty
    yield (
        order.charge(dollars(60), on=sunday, paid_by=cards, split={jo: 2, lee: -2})
        .recorded_by(lee, at=instant("2026-10-11 19:01Z"))
        .expect_rejection(because="A share weight must be a positive whole number.")
    )
    yield empty

    receipt = order.charge(
        dollars(60), on=sunday, paid_by=cards, split={jo: 2, lee: 4}
    ).recorded_by(lee, at=instant("2026-10-11 19:02Z"))
    yield receipt
    yield expect(
        group.has_history(receipt),
        order.has_contributions(cards),
        order.has_shares({jo: dollars(20), lee: dollars(40)}),
        jo.is_settled(),
        lee.owes(dollars(40)),
        maya.can_collect(dollars(40)),
        group.suggests(transfer(lee, maya, dollars(40))),
    )
