"""Split a separate fee on every transfer. Compare a flat $2 with 1%, half cents up."""

from casebook import (
    Member,
    Money,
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

maya = member("Maya", id=2)
jo_first, jo_last = member("Jo", id=1), member("Jo", id=3)
lower_id = circle("Home", members=(maya, jo_first))
higher_id = circle("Home", members=(maya, jo_last))
saturday = day("2026-10-10")
camera = expense("camera")
fee = expense("transfer-fee")
return_fee = expense("return-fee")
closed = expect(group.everyone_is_settled(), group.suggests())
penny = cents(1)


def purchase(jo: Member, amount: Money) -> Steps:
    """Maya pays for a camera. The whole amount Jo sends reaches Maya."""
    yield maya.pays_for(
        camera.id, dollars(202), on=saturday, split=equal_shares(maya, jo)
    ).recorded_by(maya, at=instant("2026-10-10 10:00Z"))
    yield expect(
        camera.has_shares({maya: dollars(101), jo: dollars(101)}),
        jo.owes(dollars(101)),
        group.suggests(transfer(jo, maya, dollars(101))),
    )
    yield jo.pays(maya, amount, on=saturday, id="camera-money").recorded_by(
        jo, at=instant("2026-10-10 11:00Z")
    )
    yield expect(group.has_payment_total(amount, sender=jo, recipient=maya))


def service_charge(jo: Member, amount: Money, jo_share: Money, maya_share: Money) -> Steps:
    yield (
        jo.pays_for(fee.id, amount, on=saturday, split=equal_shares(jo, maya))
        .recorded_by(jo, at=instant("2026-10-10 11:01Z"))
        .focus_on(jo, note="The service charges Jo separately. The friends split the fee equally.")
    )
    yield expect(
        fee.has_contributions({jo: amount}),
        fee.has_shares({jo: jo_share, maya: maya_share}),
        group.has_payment_count(1),
    )


def last_cent(sender: Member, recipient: Member, total: Money, count: int) -> Steps:
    yield expect(
        sender.owes(penny),
        recipient.can_collect(penny),
        group.suggests(transfer(sender, recipient, penny)),
    )
    yield (
        sender.pays(recipient, penny, on=saturday, id="last-cent")
        .recorded_by(sender, at=instant("2026-10-10 11:30Z"))
        .with_note("The fee on a penny rounds to zero.")
    )
    yield closed
    yield expect(
        group.has_payment_count(count),
        group.has_payment_total(total),
        payment("last-cent").has_amount(penny),
    )


@scenario(id="fee.maya_first", start=higher_id)
def case_maya_first() -> Steps:
    """Maya takes 51¢ of the fee. She owes Jo a penny after receiving $100.50."""
    yield from purchase(jo_last, cents(10050))
    yield expect(jo_last.owes(cents(50)))
    yield from service_charge(jo_last, cents(101), cents(50), cents(51))
    yield from last_cent(maya, jo_last, cents(10051), 2)


@scenario(id="fee.jo_first", start=lower_id)
def case_jo_first() -> Steps:
    """Jo takes 51¢ of the fee. The same $100.50 settles both members."""
    yield from purchase(jo_first, cents(10050))
    yield expect(jo_first.owes(cents(50)))
    yield from service_charge(jo_first, cents(101), cents(51), cents(50))
    yield closed
    yield expect(group.has_payment_total(cents(10050)), group.has_payment_count(1))


@scenario(id="fee.below", start=higher_id)
def case_below() -> Steps:
    """Jo sends $100.49. The fee falls to $1 and Jo still owes Maya a penny."""
    yield from purchase(jo_last, cents(10049))
    yield expect(jo_last.owes(cents(51)))
    yield from service_charge(jo_last, dollars(1), cents(50), cents(50))
    yield from last_cent(jo_last, maya, cents(10050), 2)


def full_suggestion(jo: Member, jo_share: Money, maya_share: Money) -> Steps:
    """Send each suggestion in full and share each resulting charge."""
    yield from purchase(jo, dollars(101))
    yield closed
    yield from service_charge(jo, cents(101), jo_share, maya_share)
    yield expect(group.suggests(transfer(maya, jo, maya_share)))
    yield maya.pays(jo, maya_share, on=saturday, id="return").recorded_by(
        maya, at=instant("2026-10-10 11:15Z")
    )
    yield closed
    yield maya.pays_for(
        return_fee.id, penny, on=saturday, split=equal_shares(maya, jo)
    ).recorded_by(maya, at=instant("2026-10-10 11:16Z"))
    yield expect(
        group.has_payment_count(2),
        group.has_payment_total(maya_share, sender=maya, recipient=jo),
        return_fee.has_contributions({maya: penny}),
    )


@scenario(id="fee.full_maya_first", start=higher_id)
def case_full_maya_first() -> Steps:
    """After Jo sends $101, Maya sends back 51¢ and bears the penny fee herself."""
    yield from full_suggestion(jo_last, cents(50), cents(51))
    yield expect(
        return_fee.has_shares({maya: penny, jo_last: cents(0)}),
        group.has_payment_count(2),
        group.has_payment_total(cents(10151)),
    )
    yield closed


@scenario(id="fee.full_jo_first", start=lower_id)
def case_full_jo_first() -> Steps:
    """After Jo sends $101, Maya sends back 50¢ and Jo has to send another penny."""
    yield from full_suggestion(jo_first, cents(51), cents(50))
    yield expect(return_fee.has_shares({maya: cents(0), jo_first: penny}))
    yield from last_cent(jo_first, maya, cents(10151), 3)


@scenario(id="flat.follow", start=higher_id)
def case_flat_follow() -> Steps:
    """Sending the $101 and sharing a $2 fee leaves a dollar to send back after every transfer."""
    yield from purchase(jo_last, dollars(101))
    yield closed
    yield from service_charge(jo_last, dollars(2), dollars(1), dollars(1))
    yield expect(
        group.suggests(transfer(maya, jo_last, dollars(1))),
        maya.owes(dollars(1)),
        jo_last.can_collect(dollars(1)),
    )
    for i, (sender, recipient) in enumerate(((maya, jo_last), (jo_last, maya)), start=1):
        charge = expense(f"fee-{i}")
        yield sender.pays(recipient, dollars(1), on=saturday, id=f"return-{i}").recorded_by(
            sender, at=instant(f"2026-10-10 11:{i}0Z")
        )
        yield closed
        yield sender.pays_for(
            charge.id, dollars(2), on=saturday, split=equal_shares(maya, jo_last)
        ).recorded_by(sender, at=instant(f"2026-10-10 11:{i}1Z"))
        yield expect(
            charge.has_contributions({sender: dollars(2)}),
            charge.has_shares({maya: dollars(1), jo_last: dollars(1)}),
            sender.can_collect(dollars(1)),
            recipient.owes(dollars(1)),
            group.suggests(transfer(recipient, sender, dollars(1))),
        )
    yield expect(group.has_payment_count(3), group.has_payment_total(dollars(103)))


@scenario(id="flat.adjust", start=higher_id)
def case_flat_adjust() -> Steps:
    """Jo sends $100. Maya’s half of the fee clears the last dollar."""
    yield from purchase(jo_last, dollars(100))
    yield expect(jo_last.owes(dollars(1)), group.suggests(transfer(jo_last, maya, dollars(1))))
    yield from service_charge(jo_last, dollars(2), dollars(1), dollars(1))
    yield closed
    yield expect(group.has_payment_count(1), group.has_payment_total(dollars(100)))
