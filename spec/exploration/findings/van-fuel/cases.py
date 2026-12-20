"""Changing who paid affects how a later increase to the same rental is handled."""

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

maya, jo, lee = member("Maya", id=1), member("Jo", id=2), member("Lee", id=3)
club = circle("Music club", members=(maya, jo, lee))
trip = day("2026-10-17")
van = expense("van")
cards = {maya: dollars(250), jo: dollars(150)}
halves = equal_shares(maya, jo)
original_shares = {maya: dollars(200), jo: dollars(200)}
revised_shares = {maya: dollars(240), jo: dollars(240)}
refund = transfer(maya, jo, dollars(40))
top_up = transfer(jo, maya, dollars(40))
first = instant("2026-10-17 10:00Z")
second = instant("2026-10-17 10:10Z")
before_fee = instant("2026-10-17 10:30Z")
fee = van.correct_charge(dollars(480)).recorded_by(lee, at=instant("2026-10-18 09:00Z"))
final = instant("2026-10-18 09:30Z")


def two_cards() -> Steps:
    initial = maya.pays_for(van.id, dollars(400), on=trip, split=halves).recorded_by(lee, at=first)
    yield initial
    yield expect(
        van.has_contributions({maya: dollars(400)}),
        group.suggests(transfer(jo, maya, dollars(200))),
    )
    restored = van.correct_charge(dollars(400), paid_by=cards).recorded_by(jo, at=second)
    yield restored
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
        group.has_history(initial, restored, sent),
        van.has_contributions(cards),
        van.has_shares(original_shares),
        payment("paid").has_amount(dollars(50)),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="van.jo_card", start=club)
def case_jo_card() -> Steps:
    """Jo’s card covers the $80 fuel fee. Maya must return $40 of the $50 Jo sent."""
    yield from two_cards()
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
        group.suggests(refund),
    )


@scenario(id="van.maya_card", start=club)
def case_maya_card() -> Steps:
    """Maya’s card covers the same fee. Jo owes another $40."""
    yield from two_cards()
    actual = {maya: dollars(330), jo: dollars(150)}
    yield van.correct_charge(dollars(480), paid_by=actual).recorded_by(lee, at=final).focus_on(jo)
    yield expect(
        van.has_contributions(actual),
        van.has_shares(revised_shares),
        group.has_payment_count(1),
        group.has_payment_total(dollars(50), sender=jo, recipient=maya),
        jo.owes(dollars(40)),
        maya.can_collect(dollars(40)),
        lee.is_settled(),
        group.suggests(top_up),
    )


@scenario(id="van.one_card", start=club)
def case_one_card() -> Steps:
    """Correcting two cards to Maya alone lets the total change without a new allocation."""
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
        group.suggests(top_up),
    )
