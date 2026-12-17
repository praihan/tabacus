"""Observed settlement between two payer corrections whose effects cancel."""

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

maya, jo = member("Maya", id=1), member("Jo", id=2)
home = circle("House cleaning", members=(maya, jo))
first, second = expense("first-visit"), expense("second-visit")
sunday = day("2026-12-13")
one = first.correct_charge(dollars(60), paid_by=maya)
two = second.correct_charge(dollars(60), paid_by=jo)
morning, afternoon = instant("2026-12-13 10:00Z"), instant("2026-12-13 14:00Z")


def swapped_receipts(second_price: int = 60) -> Steps:
    yield jo.pays_for(
        first.id, dollars(60), on=day("2026-12-01"), split=equal_shares(maya, jo)
    ).recorded_by(jo, at=instant("2026-12-01 12:00Z"))
    yield maya.pays_for(
        second.id, dollars(second_price), on=day("2026-12-08"), split=equal_shares(maya, jo)
    ).recorded_by(jo, at=instant("2026-12-08 12:00Z"))


receipt_shares = {maya: dollars(30), jo: dollars(30)}
correct_receipts = expect(
    first.has_contributions({maya: dollars(60)}),
    second.has_contributions({jo: dollars(60)}),
    first.has_shares(receipt_shares),
    second.has_shares(receipt_shares),
)


@scenario(id="cleaning.wait_for_both_edits", start=home)
def case_wait() -> Steps:
    """Waiting for the two payer corrections leaves the house settled without a transfer."""
    yield from swapped_receipts()
    yield expect(group.everyone_is_settled())
    yield one.recorded_by(maya, at=morning)
    yield expect(group.suggests(transfer(jo, maya, dollars(60))))
    yield two.recorded_by(jo, at=afternoon).focus_on(jo)
    yield correct_receipts
    yield expect(group.everyone_is_settled(), group.suggests(), group.has_payment_count(0))


@scenario(id="cleaning.pay_between_edits", start=home)
def case_pay_between() -> Steps:
    """Following each current suggestion moves the same $60 out and back."""
    yield from swapped_receipts()
    yield expect(group.everyone_is_settled())
    yield one.recorded_by(maya, at=morning)
    yield expect(group.suggests(transfer(jo, maya, dollars(60))))
    yield jo.pays(maya, dollars(60), on=sunday, id="morning-payment").recorded_by(
        jo, at=instant("2026-12-13 11:00Z")
    )
    yield expect(group.everyone_is_settled())
    yield two.recorded_by(jo, at=afternoon).focus_on(jo)
    yield correct_receipts
    yield expect(
        payment("morning-payment").has_amount(dollars(60)),
        group.suggests(transfer(maya, jo, dollars(60))),
    )
    yield maya.pays(jo, dollars(60), on=sunday, id="afternoon-payment").recorded_by(
        maya, at=instant("2026-12-13 15:00Z")
    )
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(2),
        group.has_payment_total(dollars(120)),
        group.has_payment_total(dollars(60), sender=maya, recipient=jo),
        group.has_payment_total(dollars(60), sender=jo, recipient=maya),
    )


@scenario(id="cleaning.correct_second_first", start=home)
def case_wait_reverse() -> Steps:
    """Correcting the second payer first reverses the interim suggestion, then it clears."""
    yield from swapped_receipts()
    yield expect(group.everyone_is_settled())
    yield two.recorded_by(jo, at=morning)
    yield expect(group.suggests(transfer(maya, jo, dollars(60))))
    yield one.recorded_by(maya, at=afternoon)
    yield correct_receipts
    yield expect(group.everyone_is_settled(), group.has_payment_count(0))


@scenario(id="cleaning.unequal_visits_wait", start=home)
def case_unequal_visits() -> Steps:
    """For $60 and $50 visits Jo owes $5 after both corrections, down from $55 in between."""
    yield from swapped_receipts(second_price=50)
    yield expect(group.suggests(transfer(maya, jo, dollars(5))))
    yield one.recorded_by(maya, at=morning)
    yield expect(group.suggests(transfer(jo, maya, dollars(55))))
    yield second.correct_charge(dollars(50), paid_by=jo).recorded_by(jo, at=afternoon)
    yield expect(group.suggests(transfer(jo, maya, dollars(5))))
