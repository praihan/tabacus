"""Observed settlement when only Jo can use her leftover room pledge for pizza."""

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
    named_split,
    payment,
    scenario,
    step,
    transfer,
)
from casebook.declaration.vocabulary import Member

maya, jo, leo = member("Maya", id=1), member("Jo", id=2), member("Leo", id=3)
party = circle("Family party", members=(maya, jo, leo))
friday, saturday = day("2026-12-11"), day("2026-12-12")
room, pizza = expense("room"), expense("pizza")
venue, food = named_split("room-pledges"), named_split("pizza-pledge")
room_terms, food_terms = venue.definition("booking"), food.definition("party")


advances = expect(
    payment("maya-advance").has_amount(dollars(60)),
    payment("maya-advance").was_paid_on(friday),
    payment("jo-advance").has_amount(dollars(60)),
    payment("jo-advance").was_paid_on(friday),
)


def lower_room_price() -> Steps:
    # Friday's entry is a quote. Leo only pays the venue once, at Saturday's lower price.
    yield room_terms.starts_on(friday, weights=equal_shares(maya, jo)).recorded_by(
        leo, at=instant("2026-12-11 10:00Z")
    )
    yield leo.pays_for(room.id, dollars(120), on=friday, split=venue).recorded_by(
        leo, at=instant("2026-12-11 10:05Z")
    )
    yield expect(room.has_shares({maya: dollars(60), jo: dollars(60)}))
    yield maya.pays(leo, dollars(60), on=friday, id="maya-advance").recorded_by(
        maya, at=instant("2026-12-11 11:00Z")
    )
    yield jo.pays(leo, dollars(60), on=friday, id="jo-advance").recorded_by(
        jo, at=instant("2026-12-11 12:00Z")
    )
    yield expect(group.everyone_is_settled())
    yield room.correct_charge(dollars(80)).recorded_by(leo, at=instant("2026-12-12 13:00Z"))
    yield expect(
        room.has_contributions({leo: dollars(80)}),
        room.has_shares({maya: dollars(40), jo: dollars(40)}),
    )
    yield advances
    yield expect(group.suggests(transfer(leo, maya, dollars(20)), transfer(leo, jo, dollars(20))))


@step
def room_first(time: str) -> Steps:
    yield room_terms.correct_to(weights={maya: 3, jo: 1}).recorded_by(leo, at=instant(time))
    yield expect(
        room.has_shares({maya: dollars(60), jo: dollars(20)}),
        room.has_contributions({leo: dollars(80)}),
    )
    yield advances


def pizza_bill(price: int, *people: Member) -> Steps:
    yield food_terms.starts_on(saturday, weights=equal_shares(*people)).recorded_by(
        leo, at=instant("2026-12-12 14:00Z")
    )
    yield leo.pays_for(pizza.id, dollars(price), on=saturday, split=food).recorded_by(
        leo, at=instant("2026-12-12 14:05Z")
    )
    yield expect(pizza.has_contributions({leo: dollars(price)}))


def return_to_maya() -> Steps:
    yield expect(group.suggests(transfer(leo, maya, dollars(20))))
    yield leo.pays(maya, dollars(20), on=saturday, id="room-return").recorded_by(
        leo, at=instant("2026-12-12 15:00Z")
    )
    yield expect(group.everyone_is_settled())


@scenario(id="party.apply_room_priority_before_pizza", start=party)
def case_jo_covers_pizza() -> Steps:
    """Jo's $40 left after the room covers all the pizza without another transfer."""
    yield from lower_room_price()
    yield room_first("2026-12-12 13:30Z")
    yield expect(group.suggests(transfer(leo, jo, dollars(40))))
    yield from pizza_bill(40, jo)
    yield expect(
        pizza.has_shares({jo: dollars(40)}),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="party.return_after_using_apparent_credit", start=party)
def case_leo_pays_for_half_the_pizza() -> Steps:
    """Using only Jo's apparent $20 for pizza sends $20 to Maya and back."""
    yield from lower_room_price()
    yield from pizza_bill(40, jo, leo)
    yield expect(pizza.has_shares({jo: dollars(20), leo: dollars(20)}))
    yield from return_to_maya()
    yield room_first("2026-12-12 16:00Z")
    yield food_terms.correct_to(weights={jo: 1}).recorded_by(leo, at=instant("2026-12-12 16:05Z"))
    yield expect(
        pizza.has_shares({jo: dollars(40)}),
        payment("room-return").has_amount(dollars(20)),
        group.suggests(transfer(maya, leo, dollars(20))),
    )
    yield maya.pays(leo, dollars(20), on=saturday, id="restore").recorded_by(
        maya, at=instant("2026-12-12 17:00Z")
    )
    yield expect(group.everyone_is_settled())


@scenario(id="party.smaller_pizza_before_return", start=party)
def case_check_room_before_return() -> Steps:
    """For a $20 pizza, fixing only the room shares changes who gets the entire $20 back."""
    yield from lower_room_price()
    yield from pizza_bill(20, jo)
    yield expect(
        pizza.has_shares({jo: dollars(20)}),
        group.suggests(transfer(leo, maya, dollars(20))),
        maya.can_collect(dollars(20)),
    )
    yield room_first("2026-12-12 16:00Z").focus_on(jo)
    yield expect(
        pizza.has_shares({jo: dollars(20)}),
        group.suggests(transfer(leo, jo, dollars(20))),
        jo.can_collect(dollars(20)),
    )
    yield leo.pays(jo, dollars(20), on=saturday, id="unused-pledge").recorded_by(
        leo, at=instant("2026-12-12 17:00Z")
    )
    yield expect(group.everyone_is_settled())


@scenario(id="party.smaller_pizza_after_return", start=party)
def case_check_room_after_return() -> Steps:
    """After Leo follows the first $20 suggestion, Maya has to pass that money on to Jo."""
    yield from lower_room_price()
    yield from pizza_bill(20, jo)
    yield expect(pizza.has_shares({jo: dollars(20)}))
    yield from return_to_maya()
    yield room_first("2026-12-12 16:00Z").focus_on(jo)
    yield expect(
        pizza.has_shares({jo: dollars(20)}),
        payment("room-return").has_amount(dollars(20)),
        group.suggests(transfer(maya, jo, dollars(20))),
        jo.can_collect(dollars(20)),
    )
    yield maya.pays(jo, dollars(20), on=saturday, id="forward").recorded_by(
        maya, at=instant("2026-12-12 17:00Z")
    )
    yield expect(
        group.everyone_is_settled(), group.has_payment_total(dollars(20), sender=maya, recipient=jo)
    )
