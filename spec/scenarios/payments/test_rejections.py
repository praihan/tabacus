"""Payments require a positive amount and two distinct members. Rejected payments leave no edit.

Related design

- [Payment requirements](../../design/payments.md#recording)
"""

from casebook import (
    Steps,
    cents,
    circle,
    day,
    dollars,
    expect,
    group,
    instant,
    member,
    payment,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya

home = circle("Home", members=(maya, jo))


@scenario(id="payments.self_payment_rejected", start=home)
def case_self_payment() -> Steps:
    """Recording a payment to yourself is rejected"""
    yield (
        maya.pays(maya, dollars(1), on=day("2026-09-01"), id="self")
        .recorded_by(maya, at=instant("2026-09-01 12:00Z"))
        .expect_rejection(because="A payment needs two distinct members.")
    )

    yield expect(group.has_history())


@scenario(id="payments.nonpositive_amount_rejected", start=home)
def case_nonpositive_payment() -> Steps:
    """Both zero and negative payments are rejected"""
    yield (
        jo.pays(maya, cents(0), on=day("2026-09-01"), id="zero")
        .recorded_by(jo, at=instant("2026-09-01 12:00Z"))
        .expect_rejection(because="A payment amount must be a positive number of whole cents.")
    )

    yield (
        jo.pays(maya, cents(-1), on=day("2026-09-01"), id="negative")
        .recorded_by(jo, at=instant("2026-09-01 12:01Z"))
        .expect_rejection(because="A payment amount must be a positive number of whole cents.")
    )

    yield expect(group.has_history())


lee, sam = member("Lee", id=3), member("Sam", id=4)
saturday = day("2026-10-10")


@scenario(id="payments.both_parties_must_belong", start=circle("Club", members=(maya, jo, lee)))
def case_both_parties_must_belong() -> Steps:
    """A $60 payment with Sam on either side cannot settle Jo's train fare."""
    tickets = maya.pays_for("train", dollars(120), on=saturday, split={maya: 1, jo: 1}).recorded_by(
        maya, at=instant("2026-10-10 09:00Z")
    )
    yield tickets
    due = expect(
        group.has_history(tickets),
        group.has_payment_count(0),
        jo.owes(dollars(60)),
        maya.can_collect(dollars(60)),
        lee.is_settled(),
        group.suggests(suggested_payment(jo, maya, dollars(60))),
    )
    yield due

    reason = "Both payment members must belong to the circle."
    yield (
        sam.pays(maya, dollars(60), on=saturday, id="fare")
        .recorded_by(lee, at=instant("2026-10-10 10:00Z"))
        .expect_rejection(because=reason)
    )
    yield due
    yield (
        jo.pays(sam, dollars(60), on=saturday, id="fare")
        .recorded_by(lee, at=instant("2026-10-10 10:01Z"))
        .expect_rejection(because=reason)
        .focus_on(jo, note="Sam is outside Club. Lee submits all three attempts.")
    )
    yield due

    fare = jo.pays(maya, dollars(60), on=saturday, id="fare").recorded_by(
        lee, at=instant("2026-10-10 10:02Z")
    )
    yield fare
    yield expect(
        group.has_history(tickets, fare),
        payment("fare").has_applied_amount(dollars(60)),
        group.has_payment_count(1),
        group.everyone_is_settled(),
        group.suggests(),
    )
