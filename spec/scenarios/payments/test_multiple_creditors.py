"""When the plan suggests two recipients, the full applied amount goes to the recorded recipient.

Related design

- [Recording a payment](../../design/payments.md#recording)
- [Partial payments and overpayments](../../design/payments.md#amounts)
- [Calculating balances](../../design/balances.md#calculation)
"""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    group,
    instant,
    member,
    payment,
    scenario,
    suggested_payment,
)

jo, maya, leo = member("Jo", id=1), member("Maya", id=2), member("Leo", id=3)
friends = circle("Friends", members=(jo, maya, leo))
thursday = day("2026-10-08")
friday = day("2026-10-09")
saturday = day("2026-10-10")
fare = dollars(100)
meal = dollars(80)
share = dollars(40)


def both_bills() -> Steps:
    """Maya covers Jo's ticket, then Leo buys dinner for Jo and Maya."""
    yield maya.pays_for("concert", fare, on=thursday, split={jo: 1}).recorded_by(
        maya, at=instant("2026-10-08 12:00Z")
    )
    yield expect(
        jo.owes(fare),
        maya.can_collect(fare),
        leo.is_settled(),
        group.suggests(suggested_payment(jo, maya, fare)),
    )

    yield leo.pays_for("dinner", meal, on=friday, split=equal_weights(jo, maya)).recorded_by(
        leo, at=instant("2026-10-09 19:00Z")
    )
    yield expect(
        jo.owes(dollars(140)),
        maya.can_collect(dollars(60)),
        leo.can_collect(meal),
        group.suggests(suggested_payment(jo, maya, dollars(60)), suggested_payment(jo, leo, meal)),
    )


@scenario(id="payments.ticket_after_dinner", start=friends)
def case_ticket_after_dinner() -> Steps:
    """Recording Jo's $100 ticket payment leaves Jo and Maya owing Leo $40 each.

    Jo paid Maya on Thursday. By Saturday, when Maya records it,
    the dinner has reduced Maya's credit to $60.
    """
    yield from both_bills()
    ticket = payment("ticket")
    recorded_at = instant("2026-10-10 09:00Z")
    yield (
        jo.pays(maya, fare, on=thursday, id=ticket.id)
        .recorded_by(maya, at=recorded_at)
        .focus_on(maya)
    )
    yield expect(
        jo.owes(share),
        maya.owes(share),
        leo.can_collect(meal),
        group.suggests(suggested_payment(jo, leo, share), suggested_payment(maya, leo, share)),
        ticket.has_applied_amount(fare),
        ticket.is_dated(thursday),
        ticket.was_recorded_by(maya, at=recorded_at),
        group.has_payment_count(1),
        group.has_payment_total(fare, sender=jo, recipient=maya),
    )
    yield jo.pays(leo, share, on=saturday, id="jo-dinner").recorded_by(
        jo, at=instant("2026-10-10 10:00Z")
    )
    yield maya.pays(leo, share, on=saturday, id="maya-dinner").recorded_by(
        maya, at=instant("2026-10-10 11:00Z")
    )
    yield expect(
        group.has_payment_count(3),
        group.has_payment_total(dollars(180)),
        group.has_payment_total(dollars(140), sender=jo),
        group.has_payment_total(share, sender=maya),
        group.has_payment_total(meal, recipient=leo),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="payments.full_debt_to_one_recipient", start=friends)
def case_full_debt_to_one_recipient() -> Steps:
    """Jo sends her entire $140 debt to Maya. Maya now owes Leo $80."""
    yield from both_bills()
    yield (
        jo.pays(maya, dollars(140), on=saturday, id="both")
        .recorded_by(maya, at=instant("2026-10-10 09:00Z"))
        .focus_on(maya)
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(dollars(140), sender=jo, recipient=maya),
        group.has_payment_count(0, recipient=leo),
        jo.is_settled(),
        maya.owes(meal),
        leo.can_collect(meal),
        group.suggests(suggested_payment(maya, leo, meal)),
    )


@scenario(id="payments.overpayment_to_one_recipient", start=friends)
def case_overpayment_to_one_recipient() -> Steps:
    """Jo sends Maya $150. Maya owes $10 back to Jo and $80 to Leo."""
    yield from both_bills()
    yield (
        jo.pays(maya, dollars(150), on=saturday, id="both")
        .recorded_by(maya, at=instant("2026-10-10 09:00Z"))
        .focus_on(maya)
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(dollars(150), sender=jo, recipient=maya),
        group.has_payment_count(0, recipient=leo),
        jo.can_collect(dollars(10)),
        maya.owes(dollars(90)),
        leo.can_collect(meal),
        group.suggests(
            suggested_payment(maya, jo, dollars(10)), suggested_payment(maya, leo, meal)
        ),
    )
