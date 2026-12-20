"""Use supported one-off weights to compare an equal bill and a personal item."""

from casebook import (
    Member,
    Steps,
    circle,
    day,
    dollars,
    expect,
    expense,
    group,
    instant,
    member,
    payment,
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
stay = circle("Hotel", members=(maya, jo))
checkout = day("2026-11-01")
hotel = expense("hotel")
massage = expense("massage")
room_payment = payment("room")
original_cards = {maya: dollars(150), jo: dollars(50)}
original_shares = {maya: dollars(100), jo: dollars(100)}
first = hotel.charge(
    dollars(200), on=checkout, paid_by=original_cards, split={maya: 100, jo: 100}
).recorded_by(maya, at=instant("2026-11-01 08:00Z"))
second = jo.pays(maya, dollars(50), on=checkout, id=room_payment.id).recorded_by(
    jo, at=instant("2026-11-01 08:05Z")
)
invoice = instant("2026-11-01 10:00Z")


def room() -> Steps:
    yield first
    yield expect(
        hotel.has_contributions(original_cards),
        hotel.has_shares(original_shares),
        group.suggests(transfer(jo, maya, dollars(50))),
    )
    yield second
    yield expect(group.everyone_is_settled(), group.suggests())


def receipts() -> Steps:
    yield expect(
        room_payment.has_amount(dollars(50)),
        group.has_payment_count(1),
        group.has_payment_total(dollars(50), sender=jo, recipient=maya),
    )


@scenario(id="hotel.together", start=stay)
def case_together() -> Steps:
    """The total rises to $280. Updating both cards keeps the two $140 shares even."""
    yield from room()
    yield (
        hotel.correct_charge(dollars(280))
        .recorded_by(jo, at=instant("2026-11-01 09:55Z"))
        .expect_rejection(
            because="Payer amounts total 20000 cents. The expense charge is 28000 cents."
        )
    )
    yield expect(
        group.has_history(first, second),
        hotel.has_contributions(original_cards),
        hotel.has_shares(original_shares),
        group.everyone_is_settled(),
    )
    cards = {maya: dollars(190), jo: dollars(90)}
    yield (
        hotel.correct_charge(dollars(280), paid_by=cards)
        .recorded_by(jo, at=invoice)
        .focus_on(
            jo, note="The invoice includes Maya’s $80 massage. The hotel put $40 more on each card."
        )
    )
    yield from receipts()
    yield expect(
        hotel.has_contributions(cards),
        hotel.has_shares({maya: dollars(140), jo: dollars(140)}),
        group.everyone_is_settled(),
        group.suggests(),
    )


def separate(person: Member) -> Steps:
    yield from room()
    cards = {maya: dollars(40), jo: dollars(40)}
    yield (
        massage.charge(dollars(80), on=checkout, paid_by=cards, split={person: 1})
        .recorded_by(jo, at=invoice)
        .focus_on(
            jo, note=f"The hotel split the cost between both cards. {person.name} used the massage."
        )
    )
    yield from receipts()
    yield expect(
        hotel.has_contributions(original_cards),
        hotel.has_shares(original_shares),
        massage.has_contributions(cards),
        massage.has_shares({person: dollars(80)}),
    )


@scenario(id="hotel.maya", start=stay)
def case_maya() -> Steps:
    """Maya takes the massage. Jo can collect $40."""
    yield from separate(maya)
    yield expect(
        jo.can_collect(dollars(40)),
        maya.owes(dollars(40)),
        group.suggests(transfer(maya, jo, dollars(40))),
    )


@scenario(id="hotel.jo", start=stay)
def case_jo() -> Steps:
    """Jo takes the massage. She owes Maya $40."""
    yield from separate(jo)
    yield expect(
        jo.owes(dollars(40)),
        maya.can_collect(dollars(40)),
        group.suggests(transfer(jo, maya, dollars(40))),
    )
