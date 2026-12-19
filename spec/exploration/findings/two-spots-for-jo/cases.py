"""Fixed Circles model allocations before and after recognizing two references to Jo."""

from collections.abc import Mapping

from casebook import (
    Member,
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
    named_split,
    payment,
    scenario,
    transfer,
)

maya, jo, lee = member("Maya", id=1), member("Jo", id=2), member("Lee", id=3)
second = member("Jo account", id=4)
three = circle("Rail weekend", members=(maya, jo, lee))
four = circle("Rail weekend", members=(maya, jo, lee, second))
today = day("2026-12-12")
noon = instant("2026-12-12 12:00Z")
supper = instant("2026-12-12 19:00Z")
meals = named_split("meals")
terms = meals.definition("saturday")
dinner = expense("dinner")
fare = expense("train")
admission = expense("pass")


def travel(account: Member) -> Steps:
    """Lee records the cash payment from Jo's original spot."""
    yield maya.pays_for(fare.id, dollars(120), on=today, split={jo: 1}).recorded_by(maya, at=noon)
    yield jo.pays(maya, dollars(60), on=today, id="cash").recorded_by(lee, at=noon)
    yield account.pays_for(admission.id, dollars(60), on=today, split={maya: 1}).recorded_by(
        account, at=noon
    )
    yield expect(
        fare.has_shares({jo: dollars(120)}),
        admission.has_contributions({account: dollars(60)}),
        payment("cash").was_recorded_by(lee, at=noon),
        group.has_payment_total(dollars(60), sender=jo, recipient=maya),
        lee.is_settled(),
    )


def eat(account: Member, weights: Mapping[Member, int]) -> Steps:
    """Lee and Jo reimburse Maya for one third each."""
    yield terms.starts_on(today, weights=weights).recorded_by(maya, at=supper)
    yield maya.pays_for(dinner.id, dollars(120), on=today, split=meals).recorded_by(maya, at=supper)
    yield lee.pays(maya, dollars(40), on=today, id="lee").recorded_by(lee, at=supper)
    yield (
        account.pays(maya, dollars(40), on=today, id="jo")
        .recorded_by(account, at=supper)
        .focus_on(account)
    )
    yield expect(
        dinner.uses_definition(terms),
        group.has_payment_count(3),
        group.has_payment_total(dollars(140), recipient=maya),
        group.has_payment_total(dollars(40), sender=lee, recipient=maya),
    )


@scenario(id="rail.two_spots", start=four)
def case_two_spots() -> Steps:
    """Counting both spots at dinner creates a $70 suggestion between them."""
    yield from travel(second)
    yield expect(
        maya.is_settled(),
        jo.owes(dollars(60)),
        second.can_collect(dollars(60)),
        group.suggests(transfer(jo, second, dollars(60))),
    )
    yield from eat(second, equal_shares(maya, jo, lee, second))
    yield expect(
        dinner.has_shares({m: dollars(30) for m in (maya, jo, lee, second)}),
        group.has_payment_total(dollars(60), sender=jo),
        group.has_payment_total(dollars(40), sender=second),
        jo.owes(dollars(90)),
        second.can_collect(dollars(70)),
        lee.can_collect(dollars(10)),
        maya.can_collect(dollars(10)),
        group.suggests(
            transfer(jo, maya, dollars(10)),
            transfer(jo, lee, dollars(10)),
            transfer(jo, second, dollars(70)),
        ),
    )
    yield terms.correct_to(weights=equal_shares(maya, lee, second)).recorded_by(
        maya, at=instant("2026-12-12 20:00Z")
    )
    yield expect(
        dinner.has_shares({m: dollars(40) for m in (maya, lee, second)}),
        group.has_payment_count(3),
        group.has_payment_total(dollars(140)),
        maya.is_settled(),
        lee.is_settled(),
        jo.owes(dollars(60)),
        second.can_collect(dollars(60)),
        group.suggests(transfer(jo, second, dollars(60))),
    )


@scenario(id="rail.one_spot", start=three)
def case_one_spot() -> Steps:
    """All of Jo’s payments and purchases use the original ID. Three travelers share dinner."""
    yield from travel(jo)
    yield expect(group.everyone_is_settled(), group.suggests())
    yield from eat(jo, equal_shares(maya, jo, lee))
    yield expect(
        dinner.has_shares({m: dollars(40) for m in (maya, jo, lee)}),
        group.has_payment_total(dollars(100), sender=jo),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="rail.both_shares", start=three)
def case_both_shares() -> Steps:
    """One Jo with both dinner portions still owes Maya and Lee $10 apiece."""
    yield from travel(jo)
    yield expect(group.everyone_is_settled(), group.suggests())
    yield from eat(jo, {maya: 1, jo: 2, lee: 1})
    yield expect(
        dinner.has_shares({maya: dollars(30), jo: dollars(60), lee: dollars(30)}),
        group.has_payment_total(dollars(100), sender=jo),
        jo.owes(dollars(20)),
        maya.can_collect(dollars(10)),
        lee.can_collect(dollars(10)),
        group.suggests(transfer(jo, maya, dollars(10)), transfer(jo, lee, dollars(10))),
    )


# Maya and Jo each order two portions. Both of Jo's portions are intentional.
early, host, late = member("Jo guest", id=1), member("Maya", id=2), member("Jo account", id=3)
portions = named_split("portions")
both = portions.definition("both")
food, drink = expense("food"), expense("drinks")


def cover(first: Member, second_card: Member, weights: Mapping[Member, int]) -> Steps:
    """Jo puts $5 on each bill. Maya covers both remainders."""
    yield both.starts_on(today, weights=weights).recorded_by(host, at=noon)
    for bill, amount, payer, remainder in (
        (food, 1001, first, 501),
        (drink, 999, second_card, 499),
    ):
        cards = {host: cents(remainder), payer: dollars(5)}
        action = bill.charge(cents(amount), on=today, paid_by=cards, split=portions).recorded_by(
            host, at=supper
        )
        yield action.focus_on(host) if bill == drink else action
        yield expect(bill.has_contributions(cards), bill.uses_definition(both))
    yield expect(group.has_payment_count(0), group.has_payment_total(cents(0)))


@scenario(id="portions.separate", start=circle("Orders", members=(early, host, late)))
def case_separate() -> Steps:
    """Two portions for Maya and one per Jo spot leave everyone settled."""
    yield from cover(early, late, {host: 2, early: 1, late: 1})
    yield expect(
        food.has_shares({host: cents(501), early: cents(250), late: cents(250)}),
        drink.has_shares({host: cents(499), early: cents(250), late: cents(250)}),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="portions.guest_id", start=circle("Orders", members=(early, host)))
def case_guest_id() -> Steps:
    """Using the earlier ID for both portions gives Jo both extra cents."""
    yield from cover(early, early, {host: 2, early: 2})
    yield expect(
        food.has_shares({host: cents(500), early: cents(501)}),
        drink.has_shares({host: cents(499), early: cents(500)}),
        early.owes(cents(1)),
        host.can_collect(cents(1)),
        group.suggests(transfer(early, host, cents(1))),
    )


@scenario(id="portions.account_id", start=circle("Orders", members=(host, late)))
def case_account_id() -> Steps:
    """Using the later ID for both portions gives Maya both extra cents."""
    yield from cover(late, late, {host: 2, late: 2})
    yield expect(
        food.has_shares({host: cents(501), late: cents(500)}),
        drink.has_shares({host: cents(500), late: cents(499)}),
        host.owes(cents(1)),
        late.can_collect(cents(1)),
        group.suggests(transfer(host, late, cents(1))),
    )
