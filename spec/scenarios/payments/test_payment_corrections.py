"""Correcting a payment replaces its effect while keeping its identity and original recorder.

Related design

- [Payment corrections](../../design/payments.md#corrections)
- [Forgiveness limit](../../design/payments.md#debt-forgiveness)
- [Entry identity](../../design/ledger.md#entry-identity)
- [Edit history](../../design/ledger.md#history)
"""

from casebook import (
    PaymentKind,
    Steps,
    cents,
    circle,
    day,
    dollars,
    expect,
    expense,
    group,
    instant,
    member,
    payment,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import (
    rent_payment,
    september_rent_agreed,
    september_rent_due,
    settled_september_rent,
)


@scenario(id="payments.correct_settled_rent", start=settled_september_rent)
def case_correct_settled_rent() -> Steps:
    """Maya corrects Jo's $400 entry to $350, leaving $50 of rent due."""
    yield expect(group.everyone_is_settled())
    at = instant("2026-10-02 09:00Z")
    fix = rent_payment.correct(dollars(350)).recorded_by(maya, at=at)
    yield fix.focus_on(jo)
    yield expect(
        jo.owes(dollars(50)),
        maya.can_collect(dollars(50)),
        group.suggests(suggested_payment(jo, maya, dollars(50))),
        rent_payment.has_applied_amount(dollars(350)),
        rent_payment.was_recorded_by(jo, at=instant("2026-10-01 17:00Z")),
        group.has_payment_count(1),
        group.has_payment_total(dollars(350)),
    )
    yield settled_september_rent.steps[0].expect_rejection(
        because="Duplicate payment ID in this circle."
    )
    yield expect(
        group.has_history(
            *september_rent_agreed.steps,
            *september_rent_due.steps,
            *settled_september_rent.steps,
            fix,
        )
    )


leo = member("Leo", id=3)
sam = member("Sam", id=4)
club = circle("Club", members=(maya, jo, leo))
sunday = day("2026-10-11")
noon = instant("2026-10-11 12:00Z")


@scenario(id="payments.wrong_recipient", start=club)
def case_wrong_recipient() -> Steps:
    """Jo paid Maya twice. Correcting the first recipient removes Leo's apparent debt."""
    yield maya.pays_for("kit", dollars(50), on=sunday, split={jo: 1}).recorded_by(maya, at=noon)
    first = payment("first")
    yield jo.pays(leo, dollars(30), on=sunday, id=first.id).recorded_by(jo, at=noon)
    yield jo.pays(maya, dollars(20), on=sunday, id="second").recorded_by(jo, at=noon)
    yield expect(leo.owes(dollars(30)), maya.can_collect(dollars(30)), jo.is_settled())
    yield first.correct(recipient=maya).recorded_by(leo, at=noon).focus_on(leo)
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(2),
        group.has_payment_total(dollars(50), sender=jo, recipient=maya),
        group.has_payment_total(dollars(20), recorded_after=first),
        first.was_recorded_by(jo),
    )


@scenario(id="payments.correct_parties", start=club)
def case_correct_parties() -> Steps:
    """Jo's desk deposit was entered backwards. Only the complete correction takes effect."""
    deposit = payment("deposit")
    initial = maya.pays(jo, dollars(30), on=sunday, id=deposit.id).recorded_by(leo, at=noon)
    yield initial
    for attempt, reason in (
        (deposit.correct(sender=jo), "A payment needs two distinct members."),
        (
            deposit.correct(dollars(40), recipient=sam),
            "Both payment members must belong to the circle.",
        ),
        (deposit.correct(cents(0)), "A payment amount must be a positive number of whole cents."),
        (deposit.correct(), "A payment correction needs at least one field."),
    ):
        yield attempt.recorded_by(jo, at=noon).expect_rejection(because=reason)
    correction = deposit.correct(dollars(40), sender=jo, recipient=maya)
    yield correction.recorded_by(sam, at=noon).expect_rejection(
        because="The editor must belong to the circle."
    )
    yield expect(
        group.has_history(initial), deposit.has_applied_amount(dollars(30)), jo.owes(dollars(30))
    )
    fixed = correction.recorded_by(jo, at=noon)
    yield fixed
    yield expect(
        group.has_history(initial, fixed),
        group.has_payment_total(dollars(40), sender=jo, recipient=maya),
        jo.can_collect(dollars(40)),
        maya.owes(dollars(40)),
    )


limit = "Forgiveness exceeds the current debt or available credit."
ticket = expense("ticket")
gift = payment("gift")


@scenario(id="payments.revise_forgiveness", start=club)
def case_revise_forgiveness() -> Steps:
    """With $10 still due, Maya can correct $40 of forgiveness to $45 on a $50 ticket."""
    yield maya.pays_for(ticket.id, dollars(50), on=sunday, split={jo: 1}).recorded_by(maya, at=noon)
    yield maya.forgives(jo, dollars(40), on=sunday, id=gift.id).recorded_by(leo, at=noon)
    yield expect(jo.owes(dollars(10)))
    for attempt in (
        gift.correct(cents(5_001)),
        gift.correct(sender=leo),
        gift.correct(recipient=leo),
    ):
        yield attempt.recorded_by(maya, at=noon).expect_rejection(because=limit)
    yield expect(
        group.has_edit_count(2), gift.has_applied_amount(dollars(40)), jo.owes(dollars(10))
    )
    yield gift.correct(dollars(45)).recorded_by(maya, at=noon).focus_on(jo)
    yield expect(
        gift.has_kind(PaymentKind.FORGIVENESS),
        gift.was_recorded_by(leo),
        group.has_payment_total(dollars(45)),
        jo.owes(dollars(5)),
        maya.can_collect(dollars(5)),
    )


@scenario(id="payments.forgiveness_note_after_refund", start=club)
def case_forgiveness_note_after_refund() -> Steps:
    """A refund leaves Maya owing Jo $10. They can still fix the forgiveness date and note."""
    yield maya.pays_for(ticket.id, dollars(50), on=sunday, split={jo: 1}).recorded_by(maya, at=noon)
    yield maya.forgives(jo, dollars(40), on=sunday, id=gift.id).recorded_by(maya, at=noon)
    yield ticket.correct(dollars(30)).recorded_by(maya, at=noon)
    unchanged = expect(
        gift.has_applied_amount(dollars(40)), maya.owes(dollars(10)), jo.can_collect(dollars(10))
    )
    yield unchanged
    monday = day("2026-10-12")
    later = instant("2026-10-12 16:00Z")
    yield gift.correct(on=monday, note="Birthday").recorded_by(leo, at=later)
    yield expect(gift.is_dated(monday), gift.has_note("Birthday"))
    yield unchanged
    yield gift.correct(note=None).recorded_by(leo, at=later)
    yield expect(gift.has_note(None), gift.is_dated(monday))
    yield gift.correct(dollars(35)).recorded_by(maya, at=later).expect_rejection(because=limit)
    yield unchanged


@scenario(id="payments.correct_payment_kind", start=club)
def case_correct_payment_kind() -> Steps:
    """Jo's $60 overpayment can only become forgiveness if the amount drops to $50 or less."""
    yield maya.pays_for(ticket.id, dollars(50), on=sunday, split={jo: 1}).recorded_by(maya, at=noon)
    yield jo.pays(maya, dollars(60), on=sunday, id=gift.id, note="Ticket").recorded_by(jo, at=noon)
    yield (
        gift.correct(kind=PaymentKind.FORGIVENESS)
        .recorded_by(leo, at=noon)
        .expect_rejection(because=limit)
    )
    yield expect(gift.has_kind(PaymentKind.ORDINARY), jo.can_collect(dollars(10)))
    yield gift.correct(dollars(50), kind=PaymentKind.FORGIVENESS).recorded_by(leo, at=noon)
    yield expect(gift.has_kind(PaymentKind.FORGIVENESS), group.everyone_is_settled())
    yield gift.correct(dollars(60), kind=PaymentKind.ORDINARY).recorded_by(maya, at=noon)
    yield expect(
        gift.has_kind(PaymentKind.ORDINARY),
        gift.has_note("Ticket"),
        group.has_payment_count(1),
        jo.can_collect(dollars(10)),
        maya.owes(dollars(10)),
    )
