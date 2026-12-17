"""A real payment from a third member can represent either an advance or a gift."""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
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
family = circle("Family", members=(maya, jo, leo))
outing = named_split("ticket-cost")
terms = outing.definition("december")
ticket = expense("jos-birthday-ticket")
friday, saturday = day("2026-12-11"), day("2026-12-12")


def ticket_purchase() -> Steps:
    yield terms.starts_on(friday, weights={jo: 1}).recorded_by(
        maya, at=instant("2026-12-11 12:00Z")
    )
    yield maya.pays_for(ticket.id, dollars(60), on=friday, split=outing).recorded_by(
        maya, at=instant("2026-12-11 13:00Z")
    )
    yield expect(
        ticket.has_contributions({maya: dollars(60)}),
        ticket.has_shares({jo: dollars(60)}),
        group.suggests(transfer(jo, maya, dollars(60))),
    )


@step
def bank_gift(amount: int = 60) -> Steps:
    yield leo.pays(maya, dollars(amount), on=saturday, id="leo-to-maya").recorded_by(
        maya, at=instant("2026-12-12 09:00Z")
    )
    yield expect(
        payment("leo-to-maya").has_amount(dollars(amount)),
        payment("leo-to-maya").was_recorded_by(maya),
    )


@scenario(id="gift.sibling_pays_ticket_buyer", start=family)
def case_only_bank_record() -> Steps:
    """The bank entry settles Maya and asks birthday recipient Jo to repay Leo $60."""
    yield from ticket_purchase()
    yield bank_gift().focus_on(jo)
    yield expect(
        maya.is_settled(),
        group.suggests(transfer(jo, leo, dollars(60))),
        jo.owes(dollars(60)),
        leo.can_collect(dollars(60)),
    )
    yield jo.pays(leo, dollars(60), on=saturday, id="jo-to-leo").recorded_by(
        jo, at=instant("2026-12-12 10:00Z")
    )
    yield expect(group.everyone_is_settled())


@scenario(id="gift.sponsor_bears_ticket_cost", start=family)
def case_bear_cost() -> Steps:
    """Assigning the cost to Leo settles his gift and keeps the real merchant and bank payers."""
    yield from ticket_purchase()
    yield bank_gift()
    yield (
        terms.correct_to(weights={leo: 1})
        .recorded_by(jo, at=instant("2026-12-12 10:00Z"))
        .focus_on(jo)
    )
    yield expect(
        ticket.has_contributions({maya: dollars(60)}),
        ticket.has_shares({leo: dollars(60)}),
        payment("leo-to-maya").has_amount(dollars(60)),
        group.everyone_is_settled(),
        group.has_payment_count(0, sender=jo),
    )


@scenario(id="gift.partial_sponsorship", start=family)
def case_twenty_dollar_gift() -> Steps:
    """When Leo gives $20 and takes a third of the cost, Jo owes the remaining $40 to Maya."""
    yield from ticket_purchase()
    yield bank_gift(20)
    yield terms.correct_to(weights={jo: 2, leo: 1}).recorded_by(jo, at=instant("2026-12-12 10:00Z"))
    yield expect(
        ticket.has_shares({jo: dollars(40), leo: dollars(20)}),
        group.suggests(transfer(jo, maya, dollars(40))),
        leo.is_settled(),
    )


@scenario(id="gift.shared_terms_shift_second_ticket", start=family)
def case_second_ticket() -> Steps:
    """Changing shared ticket terms charges Leo $40 for a separate show Jo agreed to cover."""
    yield from ticket_purchase()
    other = expense("jos-second-show")
    yield maya.pays_for(other.id, dollars(40), on=friday, split=outing).recorded_by(
        maya, at=instant("2026-12-11 14:00Z")
    )
    yield bank_gift()
    yield terms.correct_to(weights={leo: 1}).recorded_by(jo, at=instant("2026-12-12 10:00Z"))
    yield expect(
        other.has_shares({leo: dollars(40)}),
        group.suggests(transfer(leo, maya, dollars(40))),
    )


@scenario(id="gift.fixed_present_after_booking_fee", start=family)
def case_booking_fee() -> Steps:
    """A one-third share grows Leo's $20 birthday present to $30 when the booking fee arrives."""
    yield from ticket_purchase()
    yield bank_gift(20)
    yield terms.correct_to(weights={jo: 2, leo: 1}).recorded_by(jo, at=instant("2026-12-12 10:00Z"))
    yield expect(group.suggests(transfer(jo, maya, dollars(40))))
    yield ticket.correct_charge(dollars(90)).recorded_by(maya, at=instant("2026-12-12 11:00Z"))
    yield expect(
        ticket.has_shares({jo: dollars(60), leo: dollars(30)}),
        payment("leo-to-maya").has_amount(dollars(20)),
        group.suggests(transfer(jo, maya, dollars(60)), transfer(leo, maya, dollars(10))),
    )
    yield terms.correct_to(weights={jo: 7, leo: 2}).recorded_by(jo, at=instant("2026-12-12 11:05Z"))
    yield expect(
        ticket.has_shares({jo: dollars(70), leo: dollars(20)}),
        leo.is_settled(),
        group.suggests(transfer(jo, maya, dollars(70))),
    )


weekend = named_split("weekend-gift")
sat_gift = weekend.definition("gift-saturday")
sun_gift = weekend.definition("gift-sunday")
sat_class, sun_class = expense("saturday-class"), expense("sunday-class")
sunday, monday = day("2026-12-13"), day("2026-12-14")


def receipt_order() -> Steps:
    # The first receipt gets the first $55 of the gift when the family uses arrival order.
    yield sun_gift.starts_on(sunday, weights={maya: 1}).recorded_by(
        maya, at=instant("2026-12-13 15:00Z")
    )
    yield maya.pays_for(sun_class.id, dollars(55), on=sunday, split=weekend).recorded_by(
        maya, at=instant("2026-12-13 15:05Z")
    )
    yield sat_gift.starts_on(saturday, weights={maya: 1, jo: 8}).recorded_by(
        maya, at=instant("2026-12-14 09:00Z")
    )
    yield maya.pays_for(sat_class.id, dollars(45), on=saturday, split=weekend).recorded_by(
        maya, at=instant("2026-12-14 09:05Z")
    )
    yield expect(
        sat_class.has_shares({maya: dollars(5), jo: dollars(40)}),
        sun_class.has_shares({maya: dollars(55)}),
        group.suggests(transfer(jo, maya, dollars(40))),
    )


def promised_order(sunday_pupil: Member) -> Steps:
    yield sat_gift.correct_to(weights={maya: 1}).recorded_by(maya, at=instant("2026-12-14 11:00Z"))
    yield sun_gift.correct_to(weights={maya: 3, sunday_pupil: 8}).recorded_by(
        maya, at=instant("2026-12-14 11:05Z")
    )
    yield expect(
        sat_class.has_shares({maya: dollars(45)}),
        sun_class.has_shares({maya: dollars(15), sunday_pupil: dollars(40)}),
        sat_class.has_contributions({maya: dollars(45)}),
        sun_class.has_contributions({maya: dollars(55)}),
    )


@step
def jo_pays() -> Steps:
    yield jo.pays(maya, dollars(40), on=monday, id="jo-class").recorded_by(
        jo, at=instant("2026-12-14 10:00Z")
    )
    yield expect(group.everyone_is_settled())


@scenario(id="gift.apply_weekend_cap_before_reimbursement", start=family)
def case_promised_order_before_paying() -> Steps:
    """Checking Saturday's receipt first leaves Leo owing $40 for Sunday."""
    yield from receipt_order()
    yield from promised_order(leo)
    yield expect(
        group.suggests(transfer(leo, maya, dollars(40))),
        jo.is_settled(),
    )


@scenario(id="gift.same_total_wrong_beneficiary", start=family)
def case_promised_order_after_paying() -> Steps:
    """Maya's total gift stays at $60 while fixing its priority makes Leo pay Jo $40."""
    yield from receipt_order()
    yield jo_pays()
    yield from promised_order(leo)
    yield expect(
        payment("jo-class").has_amount(dollars(40)),
        maya.is_settled(),
        group.suggests(transfer(leo, jo, dollars(40))),
    )
    yield leo.pays(jo, dollars(40), on=monday, id="gift-balance").recorded_by(
        leo, at=instant("2026-12-14 12:00Z")
    )
    yield expect(group.everyone_is_settled())


@scenario(id="gift.same_pupil_both_classes", start=family)
def case_one_pupil() -> Steps:
    """If Jo attends both classes, changing which receipt gets the gift first moves no money."""
    yield from receipt_order()
    yield jo_pays()
    yield from promised_order(jo)
    yield expect(group.everyone_is_settled())


def settled_weekend_repriced(saturday_price: int) -> Steps:
    yield from receipt_order()
    yield from promised_order(leo)
    yield leo.pays(maya, dollars(40), on=monday, id="leo-class").recorded_by(
        leo, at=instant("2026-12-14 12:00Z")
    )
    yield expect(group.everyone_is_settled())
    yield sat_class.correct_charge(dollars(saturday_price)).recorded_by(
        maya, at=instant("2026-12-14 13:00Z")
    )
    yield expect(
        sat_class.has_contributions({maya: dollars(saturday_price)}),
        sat_class.has_shares({maya: dollars(saturday_price)}),
        sun_class.has_shares({maya: dollars(15), leo: dollars(40)}),
        payment("leo-class").has_amount(dollars(40)),
        group.everyone_is_settled(),
    )


@scenario(id="gift.earlier_class_surcharge_uses_later_gift", start=family)
def case_ten_more_for_saturday() -> Steps:
    """A $10 increase to Jo's class properly falls on Leo when Saturday gets the gift first."""
    yield from settled_weekend_repriced(55)
    yield sun_gift.correct_to(weights={maya: 1, leo: 10}).recorded_by(
        maya, at=instant("2026-12-14 14:00Z")
    )
    yield expect(
        sun_class.has_shares({maya: dollars(5), leo: dollars(50)}),
        jo.is_settled(),
        group.suggests(transfer(leo, maya, dollars(10))),
    )


@scenario(id="gift.earlier_class_exceeds_whole_cap", start=family)
def case_twenty_more_for_saturday() -> Steps:
    """A $20 price correction leaves the ledger settled until both gift allocations are updated."""
    yield from settled_weekend_repriced(65)
    yield sat_gift.correct_to(weights={maya: 12, jo: 1}).recorded_by(
        maya, at=instant("2026-12-14 14:00Z")
    )
    yield sun_gift.correct_to(weights={leo: 1}).recorded_by(maya, at=instant("2026-12-14 14:05Z"))
    yield expect(
        sat_class.has_shares({maya: dollars(60), jo: dollars(5)}),
        sun_class.has_shares({leo: dollars(55)}),
        group.suggests(transfer(jo, maya, dollars(5)), transfer(leo, maya, dollars(15))),
    )


friday_class = expense("friday-class")


def three_classes(friday_price: int) -> Steps:
    # Jo's two classes always total $60. Leo's $60 class falls between them.
    yield maya.pays_for(friday_class.id, dollars(30), on=friday, split={maya: 1}).recorded_by(
        maya, at=instant("2026-12-11 09:00Z")
    )
    yield sat_gift.starts_on(saturday, weights={maya: 1, leo: 1}).recorded_by(
        maya, at=instant("2026-12-12 09:00Z")
    )
    yield maya.pays_for(sat_class.id, dollars(60), on=saturday, split=weekend).recorded_by(
        maya, at=instant("2026-12-12 09:05Z")
    )
    yield maya.pays_for(sun_class.id, dollars(30), on=sunday, split={jo: 1}).recorded_by(
        maya, at=instant("2026-12-13 09:00Z")
    )
    yield expect(group.suggests(transfer(jo, maya, dollars(30)), transfer(leo, maya, dollars(30))))
    yield jo.pays(maya, dollars(30), on=monday, id="jo-fees").recorded_by(
        jo, at=instant("2026-12-14 10:00Z")
    )
    yield leo.pays(maya, dollars(30), on=monday, id="leo-fees").recorded_by(
        leo, at=instant("2026-12-14 11:00Z")
    )
    yield expect(group.everyone_is_settled())

    yield friday_class.correct_charge(dollars(friday_price)).recorded_by(
        maya, at=instant("2026-12-15 09:00Z")
    )
    yield sun_class.correct_charge(dollars(60 - friday_price)).recorded_by(
        maya, at=instant("2026-12-15 09:05Z")
    )
    yield expect(
        friday_class.has_shares({maya: dollars(friday_price)}),
        sun_class.has_shares({jo: dollars(60 - friday_price)}),
        sat_class.has_shares({maya: dollars(30), leo: dollars(30)}),
        leo.is_settled(),
    )


@step
def restore_saturday_gift(remaining: int) -> Steps:
    yield sat_gift.correct_to(weights={maya: remaining, leo: 60 - remaining}).recorded_by(
        maya, at=instant("2026-12-15 10:00Z")
    )
    yield expect(
        sat_class.has_contributions({maya: dollars(60)}),
        sat_class.has_shares({maya: dollars(remaining), leo: dollars(60 - remaining)}),
        payment("jo-fees").has_amount(dollars(30)),
        payment("leo-fees").has_amount(dollars(30)),
    )


@scenario(id="gift.earlier_fee_uses_more", start=family)
def case_friday_cost_more() -> Steps:
    """A $50 Friday class leaves Leo paying Jo $20 even though their class totals never change."""
    yield from three_classes(50)
    yield expect(group.suggests(transfer(maya, jo, dollars(20))))
    yield restore_saturday_gift(10)
    yield expect(
        maya.is_settled(),
        group.suggests(transfer(leo, jo, dollars(20))),
    )


@scenario(id="gift.earlier_fee_uses_less", start=family)
def case_friday_cost_less() -> Steps:
    """At $10 for Friday and $50 for Sunday the same $20 goes from Jo to Leo."""
    yield from three_classes(10)
    yield expect(group.suggests(transfer(jo, maya, dollars(20))))
    yield restore_saturday_gift(50)
    yield expect(
        maya.is_settled(),
        group.suggests(transfer(jo, leo, dollars(20))),
    )


@scenario(id="gift.early_return_through_maya", start=family)
def case_maya_returns_before_checking_gift() -> Steps:
    """If Maya already returned $20 to Jo, Leo pays Maya instead."""
    yield from three_classes(50)
    yield expect(group.suggests(transfer(maya, jo, dollars(20))))
    tuesday = day("2026-12-15")
    yield maya.pays(jo, dollars(20), on=tuesday, id="return-jo").recorded_by(
        maya, at=instant("2026-12-15 09:30Z")
    )
    yield expect(group.everyone_is_settled())
    yield restore_saturday_gift(10)
    yield expect(group.suggests(transfer(leo, maya, dollars(20))))
    yield leo.pays(maya, dollars(20), on=tuesday, id="repay-maya").recorded_by(
        leo, at=instant("2026-12-15 11:00Z")
    )
    yield expect(group.everyone_is_settled())
