"""Jo advances the registration fee to Maya before the course opens for booking."""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    expect,
    group,
    instant,
    member,
    payment,
    scenario,
    transfer,
)

jo, maya, lee = member("Jo", id=1), member("Maya", id=2), member("Lee", id=3)
club = circle("Class", members=(jo, maya, lee))
fare = dollars(300)
fee = dollars(500)
rest = dollars(200)
monday = day("2026-11-02")
tuesday = day("2026-11-03")
friday = day("2026-11-06")
advance = payment("advance")


def holding() -> Steps:
    yield lee.pays_for("train", fare, on=monday, split={jo: 1}).recorded_by(
        lee, at=instant("2026-11-02 18:00Z")
    )
    yield expect(
        jo.owes(fare),
        lee.can_collect(fare),
        maya.is_settled(),
        group.suggests(transfer(jo, lee, fare)),
    )
    yield jo.pays(maya, fee, on=tuesday, id=advance.id).recorded_by(
        jo, at=instant("2026-11-03 09:00Z")
    )
    yield expect(
        jo.can_collect(rest),
        lee.can_collect(fare),
        maya.owes(fee),
        group.suggests(transfer(maya, jo, rest), transfer(maya, lee, fare)),
    )


train = maya.pays(lee, fare, on=tuesday, id="train-money").recorded_by(
    maya, at=instant("2026-11-03 16:00Z")
)
booking = maya.pays_for("course", fee, on=friday, split={jo: 1}).recorded_by(
    maya, at=instant("2026-11-06 10:00Z")
)
paid = expect(
    advance.has_amount(fee),
    group.has_payment_total(fare, recipient=lee),
    group.everyone_is_settled(),
    group.suggests(),
)


@scenario(id="course.train", start=club)
def case_train() -> Steps:
    """Maya follows just the $300 instruction to Lee. After booking she needs $300 from Jo."""
    yield from holding()
    yield train
    yield expect(
        maya.owes(rest),
        jo.can_collect(rest),
        lee.is_settled(),
        group.suggests(transfer(maya, jo, rest)),
    )
    yield booking.focus_on(maya)
    yield expect(
        jo.owes(fare),
        maya.can_collect(fare),
        lee.is_settled(),
        group.suggests(transfer(jo, maya, fare)),
    )
    yield jo.pays(maya, fare, on=friday, id="balance").recorded_by(
        jo, at=instant("2026-11-06 12:00Z")
    )
    yield expect(
        group.has_payment_count(3),
        group.has_payment_total(dollars(1100)),
        group.has_payment_total(dollars(800), sender=jo, recipient=maya),
        group.has_payment_total(fare, sender=maya, recipient=lee),
    )
    yield paid


@scenario(id="course.wait", start=club)
def case_wait() -> Steps:
    """Maya holds all $500 until registration. Jo still owes Lee the train fare."""
    yield from holding()
    yield booking.focus_on(maya)
    yield expect(
        jo.owes(fare),
        maya.is_settled(),
        lee.can_collect(fare),
        group.suggests(transfer(jo, lee, fare)),
    )
    yield jo.pays(lee, fare, on=friday, id="balance").recorded_by(
        jo, at=instant("2026-11-06 12:00Z")
    )
    yield expect(
        group.has_payment_count(2),
        group.has_payment_total(dollars(800)),
        group.has_payment_total(fee, sender=jo, recipient=maya),
        group.has_payment_total(fare, sender=jo, recipient=lee),
        group.has_payment_count(0, sender=maya),
    )
    yield paid


@scenario(id="course.both", start=club)
def case_both() -> Steps:
    """Maya follows both instructions. Jo then sends Maya a second $500."""
    yield from holding()
    yield train
    yield expect(group.suggests(transfer(maya, jo, rest)))
    yield maya.pays(jo, rest, on=tuesday, id="return").recorded_by(
        maya, at=instant("2026-11-03 16:10Z")
    )
    yield expect(
        group.everyone_is_settled(), group.suggests(), group.has_payment_total(fee, sender=maya)
    )
    yield booking.focus_on(maya)
    yield expect(
        jo.owes(fee),
        maya.can_collect(fee),
        lee.is_settled(),
        group.suggests(transfer(jo, maya, fee)),
    )
    yield jo.pays(maya, fee, on=friday, id="balance").recorded_by(
        jo, at=instant("2026-11-06 12:00Z")
    )
    yield expect(
        group.has_payment_count(4),
        group.has_payment_total(dollars(1500)),
        group.has_payment_count(2, sender=jo, recipient=maya),
        group.has_payment_total(dollars(1000), sender=jo, recipient=maya),
        group.has_payment_total(rest, sender=maya, recipient=jo),
    )
    yield paid
