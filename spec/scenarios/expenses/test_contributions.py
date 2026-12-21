"""A payer's contribution and their share of an expense determine their balance.

Related design

- [Balance calculation](../../design/balances.md#calculation)
- [Recording an expense](../../design/expenses.md#recording)
- [Changing contributions](../../design/expenses.md#corrections)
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


@scenario(id="expenses.paying_just_your_share", start=circle("Dinner", members=(maya, jo, leo)))
def case_jo_paid_her_share() -> Steps:
    """Jo paid exactly her $30 share. Only Leo owes Maya."""
    dinner = expense("dinner")
    yield dinner.charge(
        dollars(90),
        on=day("2026-11-07"),
        paid_by={maya: dollars(60), jo: dollars(30)},
        split=equal_shares(maya, jo, leo),
    ).recorded_by(leo, at=instant("2026-11-07 12:00Z"))

    yield expect(
        dinner.has_shares({maya: dollars(30), jo: dollars(30), leo: dollars(30)}),
        jo.is_settled(),
        maya.can_collect(dollars(30)),
        leo.owes(dollars(30)),
        group.suggests(transfer(leo, maya, dollars(30))),
    )


@scenario(id="expenses.two_cards_on_first_entry", start=circle("Home", members=(maya, jo)))
def case_two_cards_on_first_entry() -> Steps:
    """Maya’s $19.99 and Jo’s $50 cover the $69.99 grocery bill exactly.

    Entering one cent too much or too little for Maya leaves
    the ledger unchanged. She still needs to enter the exact slip.
    """
    groceries = expense("groceries")
    saturday = day("2026-10-10")
    halves = equal_shares(maya, jo)
    unchanged = expect(group.has_history(), group.everyone_is_settled(), group.suggests())

    yield (
        groceries.charge(
            cents(6_999), on=saturday, paid_by={maya: dollars(20), jo: dollars(50)}, split=halves
        )
        .recorded_by(maya, at=instant("2026-10-10 14:00Z"))
        .expect_rejection(
            because="Payer amounts total 7000 cents. The expense charge is 6999 cents."
        )
    )
    yield unchanged
    yield (
        groceries.charge(
            cents(6_999), on=saturday, paid_by={maya: cents(1_998), jo: dollars(50)}, split=halves
        )
        .recorded_by(maya, at=instant("2026-10-10 14:01Z"))
        .expect_rejection(
            because="Payer amounts total 6998 cents. The expense charge is 6999 cents."
        )
    )
    yield unchanged

    cards = {maya: cents(1_999), jo: dollars(50)}
    receipt = groceries.charge(cents(6_999), on=saturday, paid_by=cards, split=halves).recorded_by(
        maya, at=instant("2026-10-10 14:02Z")
    )
    yield receipt.focus_on(maya)
    yield expect(
        group.has_history(receipt),
        groceries.has_contributions(cards),
        groceries.has_shares({maya: dollars(35), jo: cents(3_499)}),
        maya.owes(cents(1_501)),
        jo.can_collect(cents(1_501)),
        group.suggests(transfer(maya, jo, cents(1_501))),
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
    receipt = groceries.charge(
        dollars(120), on=saturday, paid_by=reversed_cards, split=equal_shares(maya, jo)
    ).recorded_by(jo, at=instant("2026-10-10 14:02Z"))
    yield receipt
    halves = groceries.has_shares({maya: dollars(60), jo: dollars(60)})
    yield expect(
        groceries.has_contributions(reversed_cards),
        halves,
        group.suggests(transfer(maya, jo, dollars(10))),
    )

    sent = maya.pays(jo, dollars(10), on=saturday, id="difference").recorded_by(
        maya, at=instant("2026-10-10 14:30Z")
    )
    yield sent
    yield expect(group.everyone_is_settled(), group.suggests())

    # The slips now list Jo first. Match each amount to the person who paid it.
    cards = {jo: dollars(50), maya: dollars(70)}
    fix = groceries.correct_charge(dollars(120), paid_by=cards).recorded_by(
        maya, at=instant("2026-10-10 18:00Z")
    )
    yield fix.focus_on(jo)
    yield expect(
        groceries.has_contributions(cards),
        halves,
        group.has_history(receipt, sent, fix),
        payment("difference").has_amount(dollars(10)),
        maya.can_collect(dollars(20)),
        jo.owes(dollars(20)),
        group.suggests(transfer(jo, maya, dollars(20))),
    )
