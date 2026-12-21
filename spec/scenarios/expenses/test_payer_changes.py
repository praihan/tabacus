"""The current payers determine whether a price increase needs a new breakdown.

Related design

- [Correcting a charge](../../design/expenses.md#corrections)
- [Reopening a settled balance](../../design/balances.md#corrections)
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
    payment,
    scenario,
    transfer,
)
from scenarios.fixtures.maya_and_jo import jo, maya

lee = member("Lee", id=3)
club = circle("Music club", members=(maya, jo, lee))
trip = day("2026-10-17")
van = expense("van")
cards = {maya: dollars(250), jo: dollars(150)}
halves = equal_shares(maya, jo)
original_shares = {maya: dollars(200), jo: dollars(200)}
revised_shares = {maya: dollars(240), jo: dollars(240)}
first = instant("2026-10-17 10:00Z")
second = instant("2026-10-17 10:10Z")
before_fee = instant("2026-10-17 10:30Z")
fee = van.correct_charge(dollars(480)).recorded_by(lee, at=instant("2026-10-18 09:00Z"))
final = instant("2026-10-18 09:30Z")


@scenario(id="expenses.add_payer_before_increase", start=club)
def case_add_payer_before_increase() -> Steps:
    """Jo's card covers the $80 fuel fee. Maya owes Jo $40 of the $50 Jo sent.

    Lee first credits Maya with the whole rental. Jo adds her card
    before settling. When the fee arrives, Lee needs both card amounts.
    """
    initial = maya.pays_for(van.id, dollars(400), on=trip, split=halves).recorded_by(lee, at=first)
    yield initial
    yield expect(
        van.has_contributions({maya: dollars(400)}),
        group.suggests(transfer(jo, maya, dollars(200))),
    )
    both_cards = van.correct_charge(dollars(400), paid_by=cards).recorded_by(jo, at=second)
    yield both_cards
    yield expect(
        van.has_contributions(cards),
        van.has_shares(original_shares),
        group.suggests(transfer(jo, maya, dollars(50))),
    )
    sent = jo.pays(maya, dollars(50), on=trip, id="paid").recorded_by(jo, at=before_fee)
    yield sent
    yield expect(group.everyone_is_settled(), group.suggests())
    yield fee.expect_rejection(
        because="Payer amounts total 40000 cents. The expense charge is 48000 cents."
    )
    yield expect(
        group.has_history(initial, both_cards, sent),
        van.has_contributions(cards),
        van.has_shares(original_shares),
        payment("paid").has_amount(dollars(50)),
        group.everyone_is_settled(),
        group.suggests(),
    )

    actual = {maya: dollars(250), jo: dollars(230)}
    yield van.correct_charge(dollars(480), paid_by=actual).recorded_by(lee, at=final).focus_on(jo)
    yield expect(
        van.has_contributions(actual),
        van.has_shares(revised_shares),
        group.has_payment_count(1),
        group.has_payment_total(dollars(50), sender=jo, recipient=maya),
        jo.can_collect(dollars(40)),
        maya.owes(dollars(40)),
        lee.is_settled(),
        group.suggests(transfer(maya, jo, dollars(40))),
    )


@scenario(id="expenses.remove_payer_before_increase", start=club)
def case_remove_payer_before_increase() -> Steps:
    """After Maya becomes the only payer, adding the fuel fee leaves Jo owing $40.

    Lee can enter the revised total on its own. Maya covers the whole increase.
    """
    initial = van.charge(dollars(400), on=trip, paid_by=cards, split=halves).recorded_by(
        lee, at=first
    )
    yield initial
    yield expect(van.has_contributions(cards), group.suggests(transfer(jo, maya, dollars(50))))
    sole = van.correct_charge(dollars(400), paid_by=maya).recorded_by(maya, at=second)
    yield sole
    yield expect(
        van.has_contributions({maya: dollars(400)}),
        van.has_shares(original_shares),
        group.suggests(transfer(jo, maya, dollars(200))),
    )
    paid = jo.pays(maya, dollars(200), on=trip, id="paid").recorded_by(jo, at=before_fee)
    yield paid
    yield expect(group.everyone_is_settled(), group.suggests())
    yield fee.focus_on(jo)
    yield expect(
        group.has_history(initial, sole, paid, fee),
        van.has_contributions({maya: dollars(480)}),
        van.has_shares(revised_shares),
        group.has_payment_count(1),
        group.has_payment_total(dollars(200), sender=jo, recipient=maya),
        jo.owes(dollars(40)),
        maya.can_collect(dollars(40)),
        lee.is_settled(),
        group.suggests(transfer(jo, maya, dollars(40))),
    )
