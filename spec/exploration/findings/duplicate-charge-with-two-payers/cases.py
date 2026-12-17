"""Correcting one dinner recorded at full price by both people who really paid."""

from casebook import (
    ActionStep,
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

maya, jo, leo = member("Maya", id=1), member("Jo", id=2), member("Leo", id=3)
dinner = circle("Bistro", members=(maya, jo, leo))
first, second = expense("maya-entry"), expense("jo-entry")
friday = day("2026-12-11")
even = equal_shares(maya, jo, leo)
real_cards = {maya: dollars(70), jo: dollars(20)}
accurate = (transfer(jo, maya, dollars(10)), transfer(leo, maya, dollars(30)))


def entries() -> Steps:
    for diner, bill in ((maya, first), (jo, second)):
        yield diner.pays_for(bill.id, dollars(90), on=friday, split=even).recorded_by(
            diner, at=instant("2026-12-11 19:00Z")
        )
    yield expect(group.suggests(transfer(leo, maya, dollars(30)), transfer(leo, jo, dollars(30))))


remove_duplicate = second.correct_charge(dollars(0)).recorded_by(
    jo, at=instant("2026-12-12 11:00Z")
)


def combine() -> ActionStep:
    action = first.correct_charge(dollars(90), paid_by=real_cards).recorded_by(
        maya, at=instant("2026-12-12 11:05Z")
    )
    return action.expect(
        first.has_contributions(real_cards),
        first.has_shares({m: dollars(30) for m in (maya, jo, leo)}),
    )


@scenario(id="cards.keep_both_contributions", start=dinner)
def case_keep_both_contributions() -> Steps:
    """Checking both slips before anybody sends money leaves Jo owing $10 and Leo $30."""
    yield from entries()
    yield remove_duplicate
    yield combine().focus_on(jo)
    yield expect(group.suggests(*accurate), jo.owes(dollars(10)), leo.owes(dollars(30)))


@scenario(id="cards.keep_one_whole_charge", start=dinner)
def case_only_one_price() -> Steps:
    """Removing the second charge from the total still leaves Jo's $20 card payment missing."""
    yield from entries()
    yield remove_duplicate.focus_on(jo)
    yield expect(
        first.has_contributions({maya: dollars(90)}),
        group.suggests(transfer(jo, maya, dollars(30)), transfer(leo, maya, dollars(30))),
        jo.owes(dollars(30)),
        leo.owes(dollars(30)),
    )


@scenario(id="cards.pay_before_checking_slips", start=dinner)
def case_already_paid() -> Steps:
    """After Leo pays both suggestions, Jo must pay Maya $10 and return $30 to Leo."""
    yield from entries()
    for to in (maya, jo):
        yield leo.pays(to, dollars(30), on=friday, id=f"leo-{to.name}").recorded_by(
            leo, at=instant("2026-12-11 20:00Z")
        )
    yield expect(group.everyone_is_settled())
    yield remove_duplicate
    yield combine()
    yield expect(group.suggests(transfer(jo, maya, dollars(10)), transfer(jo, leo, dollars(30))))
    for to in (maya, jo):
        yield expect(payment(f"leo-{to.name}").has_amount(dollars(30)))


@scenario(id="cards.separate_card_slips", start=dinner)
def case_separate_slips() -> Steps:
    """Fixing each price to its card slip preserves both contributions and shifts a cent."""
    yield from entries()
    yield first.correct_charge(dollars(70)).recorded_by(maya, at=instant("2026-12-12 11:00Z"))
    yield second.correct_charge(dollars(20)).recorded_by(jo, at=instant("2026-12-12 11:05Z"))
    yield expect(
        first.has_shares({maya: cents(2334), jo: cents(2333), leo: cents(2333)}),
        second.has_shares({maya: cents(667), jo: cents(667), leo: cents(666)}),
        group.suggests(transfer(jo, maya, dollars(10)), transfer(leo, maya, cents(2999))),
    )
