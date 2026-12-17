"""Compare paying after each saved definition, with two dated rehearsals."""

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
from casebook.declaration.vocabulary import Member, RecordedAction

maya, jo, leo = member("Maya", id=1), member("Jo", id=2), member("Leo", id=3)
band = circle("Rehearsals", members=(maya, jo, leo))
room = named_split("room")
sat, sun, mon = day("2026-12-12"), day("2026-12-13"), day("2026-12-14")
saturday = room.definition("saturday")
sunday = room.definition("sunday")
both_bills = (expense("saturday-room"), expense("sunday-room"))


def bookings() -> Steps:
    yield (
        room.definition("maya-solo")
        .starts_on(day("2026-12-01"), weights={maya: 1})
        .recorded_by(maya, at=instant("2026-12-01 12:00Z"))
    )
    for i, (bill, date) in enumerate(zip(both_bills, (sat, sun), strict=True), 12):
        yield maya.pays_for(bill.id, dollars(60), on=date, split=room).recorded_by(
            maya, at=instant(f"2026-12-{i} 13:00Z")
        )
    yield expect(group.everyone_is_settled())


def earlier(h: int) -> RecordedAction:
    return saturday.starts_on(sat, weights=equal_shares(maya, jo)).recorded_by(
        jo, at=instant(f"2026-12-14 {h:02}:00Z")
    )


def later(h: int) -> RecordedAction:
    return sunday.starts_on(sun, weights=equal_shares(jo, leo)).recorded_by(
        leo, at=instant(f"2026-12-14 {h:02}:00Z")
    )


def pay(who: Member, amount: int, ref: str, h: int) -> RecordedAction:
    return who.pays(maya, dollars(amount), on=mon, id=ref).recorded_by(
        who, at=instant(f"2026-12-14 {h:02}:30Z")
    )


correct_receipts = expect(
    both_bills[0].has_shares({maya: dollars(30), jo: dollars(30)}),
    both_bills[1].has_shares({jo: dollars(30), leo: dollars(30)}),
    both_bills[0].has_contributions({maya: dollars(60)}),
    both_bills[1].has_contributions({maya: dollars(60)}),
)


@scenario(id="rehearsal.latest_first_three_transfers", start=band)
def case_latest_first() -> Steps:
    """Updating Sunday first keeps each bill on its final terms once corrected, but Jo pays twice."""
    yield from bookings()
    yield later(9)
    yield expect(
        both_bills[0].has_shares({maya: dollars(60)}),
        group.suggests(transfer(jo, maya, dollars(30)), transfer(leo, maya, dollars(30))),
    )
    yield pay(jo, 30, "jo-sun", 9)
    yield pay(leo, 30, "leo-sun", 9)
    yield expect(group.everyone_is_settled())
    yield earlier(10).focus_on(jo)
    yield correct_receipts
    yield expect(group.suggests(transfer(jo, maya, dollars(30))))
    yield pay(jo, 30, "jo-sat", 10)
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(2, sender=jo, recipient=maya),
        group.has_payment_total(dollars(60), sender=jo, recipient=maya),
        group.has_payment_total(dollars(90)),
    )


@scenario(id="rehearsal.earliest_first_two_transfers", start=band)
def case_earliest_first() -> Steps:
    """Entering Saturday first lets Jo pay her full $60 once despite Sunday's interim roster."""
    yield from bookings()
    yield earlier(9).focus_on(jo)
    yield expect(
        both_bills[1].has_shares({maya: dollars(30), jo: dollars(30)}),
        group.suggests(transfer(jo, maya, dollars(60))),
    )
    yield pay(jo, 60, "jo-both", 9)
    yield expect(group.everyone_is_settled())
    yield later(10)
    yield correct_receipts
    yield expect(
        payment("jo-both").has_amount(dollars(60)),
        group.suggests(transfer(leo, maya, dollars(30))),
    )
    yield pay(leo, 30, "leo-sun", 10)
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(1, sender=jo, recipient=maya),
        group.has_payment_total(dollars(60), sender=jo, recipient=maya),
        group.has_payment_total(dollars(90)),
    )


@scenario(id="rehearsal.finish_both_edits", start=band)
def case_wait() -> Steps:
    """Waiting for both changes keeps Jo's two shares in a single reimbursement."""
    yield from bookings()
    yield later(9)
    yield earlier(10)
    yield correct_receipts
    yield expect(group.suggests(transfer(jo, maya, dollars(60)), transfer(leo, maya, dollars(30))))


def jo_practices_saturday() -> RecordedAction:
    return saturday.starts_on(sat, weights={jo: 1}).recorded_by(jo, at=instant("2026-12-14 09:00Z"))


@step
def leo_practices_sunday() -> Steps:
    yield sunday.starts_on(sun, weights={leo: 1}).recorded_by(leo, at=instant("2026-12-14 10:00Z"))
    yield expect(
        both_bills[0].has_shares({jo: dollars(60)}),
        both_bills[1].has_shares({leo: dollars(60)}),
    )
    for bill in both_bills:
        yield expect(bill.has_contributions({maya: dollars(60)}))


@scenario(id="rehearsal.one_receipt_for_maya", start=band)
def case_maya_gets_one_payment() -> Steps:
    """Jo covers $120 between saves and must collect Leo's $60 herself."""
    yield from bookings()
    yield jo_practices_saturday()
    yield expect(group.suggests(transfer(jo, maya, dollars(120))))
    yield pay(jo, 120, "weekend", 9)
    yield expect(group.everyone_is_settled())
    yield leo_practices_sunday()
    yield expect(group.suggests(transfer(leo, jo, dollars(60))))
    yield leo.pays(jo, dollars(60), on=mon, id="sunday").recorded_by(
        leo, at=instant("2026-12-14 10:30Z")
    )
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(1, recipient=maya),
        group.has_payment_total(dollars(180)),
    )


@scenario(id="rehearsal.two_receipts_for_maya", start=band)
def case_maya_gets_two_payments() -> Steps:
    """Waiting makes each musician reimburse the studio payer for their own session."""
    yield from bookings()
    yield jo_practices_saturday()
    yield leo_practices_sunday()
    yield expect(group.suggests(transfer(jo, maya, dollars(60)), transfer(leo, maya, dollars(60))))
    yield pay(jo, 60, "saturday", 10)
    yield pay(leo, 60, "sunday", 11)
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(2, recipient=maya),
        group.has_payment_total(dollars(120)),
    )
