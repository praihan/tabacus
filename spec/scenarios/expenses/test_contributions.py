"""A member's contribution and their share of an expense determine their balance.

Related design

- [Balance calculation](../../design/balances.md#calculation)
- [Signed contributions](../../design/expenses.md#payers-and-contributions)
- [Recording a refund](../../design/expenses.md#recording-a-refund)
- [Recording an expense](../../design/expenses.md#recording)
- [Changing contributions](../../design/expenses.md#corrections)
- [Circle membership](../../design/groups.md#membership)
- [Split participants and weights](../../design/splits.md#methods)
"""

from casebook import (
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
    payment,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya

leo = member("Leo", id=3)


@scenario(id="expenses.paying_just_your_share", start=circle("Dinner", members=(maya, jo, leo)))
def case_jo_paid_her_share() -> Steps:
    """Jo paid exactly her $30 share. Only Leo owes Maya."""
    dinner = expense("dinner")
    yield dinner.costs(
        dollars(90),
        on=day("2026-11-07"),
        contributions={maya: dollars(60), jo: dollars(30)},
        split=equal_weights(maya, jo, leo),
    ).recorded_by(leo, at=instant("2026-11-07 12:00Z"))

    yield expect(
        dinner.has_shares({maya: dollars(30), jo: dollars(30), leo: dollars(30)}),
        jo.is_settled(),
        maya.can_collect(dollars(30)),
        leo.owes(dollars(30)),
        group.suggests(suggested_payment(leo, maya, dollars(30))),
    )


@scenario(id="expenses.two_cards_on_first_entry", start=circle("Home", members=(maya, jo)))
def case_two_cards_on_first_entry() -> Steps:
    """Maya’s $19.99 and Jo’s $50 cover the $69.99 grocery bill exactly.

    Entering one cent too much or too little for Maya leaves
    the ledger unchanged. She still needs to enter the exact slip.
    """
    groceries = expense("groceries")
    saturday = day("2026-10-10")
    halves = equal_weights(maya, jo)
    unchanged = expect(group.has_history(), group.everyone_is_settled(), group.suggests())

    yield (
        groceries.costs(
            cents(6_999),
            on=saturday,
            contributions={maya: dollars(20), jo: dollars(50)},
            split=halves,
        )
        .recorded_by(maya, at=instant("2026-10-10 14:00Z"))
        .expect_rejection(because="Contributions total 7000 cents. The final cost is 6999 cents.")
    )
    yield unchanged
    yield (
        groceries.costs(
            cents(6_999),
            on=saturday,
            contributions={maya: cents(1_998), jo: dollars(50)},
            split=halves,
        )
        .recorded_by(maya, at=instant("2026-10-10 14:01Z"))
        .expect_rejection(because="Contributions total 6998 cents. The final cost is 6999 cents.")
    )
    yield unchanged

    cards = {maya: cents(1_999), jo: dollars(50)}
    receipt = groceries.costs(
        cents(6_999), on=saturday, contributions=cards, split=halves
    ).recorded_by(maya, at=instant("2026-10-10 14:02Z"))
    yield receipt.focus_on(maya)
    yield expect(
        group.has_history(receipt),
        groceries.has_contributions(cards),
        groceries.has_shares({maya: dollars(35), jo: cents(3_499)}),
        maya.owes(cents(1_501)),
        jo.can_collect(cents(1_501)),
        group.suggests(suggested_payment(maya, jo, cents(1_501))),
    )


@scenario(id="expenses.takeout_for_three", start=circle("Home", members=(maya, jo, leo)))
def case_takeout_for_three() -> Steps:
    """Jo has paid her share. Only Leo owes Maya $20 for takeout.

    Leo can reuse the expense ID after each rejected entry. Sam is
    outside Home, and each of the three diners needs a positive share weight.
    """
    sam = member("Sam", id=4)
    dinner = expense("takeout")
    sunday = day("2026-10-11")
    cards = {maya: dollars(40), jo: dollars(20)}
    diners = equal_weights(maya, jo, leo)
    empty = expect(group.has_history(), group.everyone_is_settled(), group.suggests())

    yield (
        dinner.costs(
            dollars(60),
            on=sunday,
            contributions={maya: dollars(40), sam: dollars(20)},
            split=diners,
        )
        .recorded_by(leo, at=instant("2026-10-11 19:00Z"))
        .expect_rejection(because="Every contributor must belong to the circle.")
    )
    yield empty
    yield (
        dinner.costs(
            dollars(60), on=sunday, contributions=cards, split=equal_weights(maya, jo, sam)
        )
        .recorded_by(leo, at=instant("2026-10-11 19:01Z"))
        .expect_rejection(because="Every split participant must belong to the circle.")
        .focus_on(jo, note="Dropping Sam would leave Jo owing another $10.")
    )
    yield empty
    for count in (0, -2):
        yield (
            dinner.costs(
                dollars(60), on=sunday, contributions=cards, split={maya: 1, jo: 1, leo: count}
            )
            .recorded_by(leo, at=instant("2026-10-11 19:02Z"))
            .expect_rejection(because="A share weight must be a positive whole number.")
        )
        yield empty

    receipt = dinner.costs(dollars(60), on=sunday, contributions=cards, split=diners).recorded_by(
        leo, at=instant("2026-10-11 19:03Z")
    )
    yield receipt
    yield expect(
        group.has_history(receipt),
        dinner.has_contributions(cards),
        dinner.has_shares({maya: dollars(20), jo: dollars(20), leo: dollars(20)}),
        maya.can_collect(dollars(20)),
        jo.is_settled(),
        leo.owes(dollars(20)),
        group.suggests(suggested_payment(leo, maya, dollars(20))),
    )


@scenario(id="expenses.swapped_card_slips", start=circle("Home", members=(maya, jo)))
def case_swapped_card_slips() -> Steps:
    """Correcting two swapped card slips after settlement leaves Jo owing Maya $20.

    Maya paid $70 and Jo paid $50. The first entry credits them
    the other way around. Maya sends $10 before they spot the swap.
    """
    groceries = expense("groceries")
    saturday = day("2026-10-10")
    reversed_cards = {maya: dollars(50), jo: dollars(70)}
    receipt = groceries.costs(
        dollars(120), on=saturday, contributions=reversed_cards, split=equal_weights(maya, jo)
    ).recorded_by(jo, at=instant("2026-10-10 14:02Z"))
    yield receipt
    halves = groceries.has_shares({maya: dollars(60), jo: dollars(60)})
    yield expect(
        groceries.has_contributions(reversed_cards),
        halves,
        group.suggests(suggested_payment(maya, jo, dollars(10))),
    )

    sent = maya.pays(jo, dollars(10), on=saturday, id="difference").recorded_by(
        maya, at=instant("2026-10-10 14:30Z")
    )
    yield sent
    yield expect(group.everyone_is_settled(), group.suggests())

    # The slips now list Jo first. Match each amount to the person who paid it.
    cards = {jo: dollars(50), maya: dollars(70)}
    fix = groceries.correct(final_cost=dollars(120), contributions=cards).recorded_by(
        maya, at=instant("2026-10-10 18:00Z")
    )
    yield fix.focus_on(jo)
    yield expect(
        groceries.has_contributions(cards),
        halves,
        group.has_history(receipt, sent, fix),
        payment("difference").has_applied_amount(dollars(10)),
        maya.can_collect(dollars(20)),
        jo.owes(dollars(20)),
        group.suggests(suggested_payment(jo, maya, dollars(20))),
    )


@scenario(id="expenses.bowling_full_refund", start=circle("Bowling", members=(maya, leo)))
def case_bowling_full_refund() -> Steps:
    """Maya receives the full $20 refund and owes Leo his $10 back."""
    bowling = expense("bowling")
    saturday = day("2026-12-12")
    cards = {maya: dollars(10), leo: dollars(10)}
    original = bowling.costs(
        dollars(20), on=saturday, contributions=cards, split=equal_weights(maya, leo)
    ).recorded_by(leo, at=instant("2026-12-12 12:00Z"))
    yield original
    yield expect(bowling.has_contributions(cards), group.everyone_is_settled())

    amounts = {maya: dollars(-10), leo: dollars(10)}
    correction = bowling.correct(final_cost=cents(0), contributions=amounts).recorded_by(
        maya, at=instant("2026-12-12 13:00Z")
    )
    yield correction.focus_on(leo, note="The alley returned both players’ money to Maya.")
    yield expect(
        group.has_history(original, correction),
        bowling.has_contributions(amounts),
        bowling.has_shares({maya: cents(0), leo: cents(0)}),
        group.has_payment_count(0),
        maya.owes(dollars(10)),
        leo.can_collect(dollars(10)),
        group.suggests(suggested_payment(maya, leo, dollars(10))),
    )

    yield maya.pays(leo, dollars(10), on=saturday, id="leos-half").recorded_by(
        leo, at=instant("2026-12-12 14:00Z")
    )
    yield expect(group.has_payment_count(1), group.everyone_is_settled(), group.suggests())


@scenario(id="expenses.bowling_partial_refund", start=circle("Bowling", members=(maya, leo)))
def case_bowling_partial_refund() -> Steps:
    """After settling the bill, Maya receives $15 back and owes Leo $7.50.

    Maya paid the alley $5 and Leo paid $15. The refund leaves Maya with
    a negative contribution and the original $5 payment to Leo still counts.
    """
    bowling = expense("bowling")
    saturday = day("2026-12-12")
    yield bowling.costs(
        dollars(20),
        on=saturday,
        contributions={maya: dollars(5), leo: dollars(15)},
        split=equal_weights(maya, leo),
    ).recorded_by(leo, at=instant("2026-12-12 12:00Z"))
    yield expect(group.suggests(suggested_payment(maya, leo, dollars(5))))
    yield maya.pays(leo, dollars(5), on=saturday, id="settle").recorded_by(
        maya, at=instant("2026-12-12 14:00Z")
    )
    yield expect(group.everyone_is_settled(), group.suggests())

    amounts = {maya: dollars(-10), leo: dollars(15)}
    yield (
        bowling.correct(final_cost=dollars(5), contributions=amounts)
        .recorded_by(maya, at=instant("2026-12-12 18:00Z"))
        .focus_on(maya, note="The bowling alley returned $15 to Maya.")
    )
    yield expect(
        bowling.has_contributions(amounts),
        bowling.has_shares({maya: cents(250), leo: cents(250)}),
        group.has_payment_count(1),
        payment("settle").has_applied_amount(dollars(5)),
        maya.owes(cents(750)),
        leo.can_collect(cents(750)),
        group.suggests(suggested_payment(maya, leo, cents(750))),
    )


@scenario(id="expenses.refund_to_nonpayer", start=circle("Lunch", members=(maya, jo)))
def case_refund_to_nonpayer() -> Steps:
    """Jo gets $2 back on a lunch Maya paid for and owes her $6.

    Maya later finds the original receipt was $12. Jo's refund still counts
    as a contribution, so they must say whose amount changed.
    """
    lunch = expense("lunch")
    bill = maya.pays_for(
        lunch.id, dollars(10), on=day("2026-10-10"), split=equal_weights(maya, jo)
    ).recorded_by(maya, at=instant("2026-10-10 12:00Z"))
    yield bill
    yield expect(lunch.has_contributions({maya: dollars(10)}), jo.owes(dollars(5)))

    amounts = {maya: dollars(10), jo: dollars(-2)}
    refund = lunch.correct(final_cost=dollars(8), contributions=amounts).recorded_by(
        jo, at=instant("2026-10-10 12:15Z")
    )
    yield refund.focus_on(jo, note="Jo owes her $4 share plus the $2 she received.")
    yield expect(
        lunch.has_contributions(amounts),
        lunch.has_shares({maya: dollars(4), jo: dollars(4)}),
        jo.owes(dollars(6)),
        maya.can_collect(dollars(6)),
    )

    yield (
        lunch.correct(dollars(10))
        .recorded_by(maya, at=instant("2026-10-10 13:00Z"))
        .expect_rejection(because="Contributions total 800 cents. The final cost is 1000 cents.")
    )
    yield expect(
        group.has_history(bill, refund), lunch.has_contributions(amounts), jo.owes(dollars(6))
    )

    corrected = {maya: dollars(12), jo: dollars(-2)}
    yield lunch.correct(final_cost=dollars(10), contributions=corrected).recorded_by(
        maya, at=instant("2026-10-10 13:01Z")
    )
    yield expect(
        lunch.has_contributions(corrected),
        lunch.has_shares({maya: dollars(5), jo: dollars(5)}),
        jo.owes(dollars(7)),
        maya.can_collect(dollars(7)),
    )
