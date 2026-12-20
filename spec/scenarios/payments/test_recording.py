"""Any member can record a transfer. Each payment has its own ID in the group.

Related design

- [Recording payments](../../design/payments.md#recording)
- [Duplicates](../../design/payments.md#duplicates)
"""

from casebook import Steps, circle, day, dollars, expect, group, instant, member, payment, scenario
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import september_rent_due


@scenario(id="payments.recipient_records_rent", start=september_rent_due)
def case_recipient_records_rent() -> Steps:
    """Maya can record the rent payment she received from Jo."""
    yield expect(jo.owes(dollars(400)))

    rent_payment = payment("jo-paid-september-rent")
    paid_on = day("2026-09-29")
    recorded_at = instant("2026-10-01 17:00Z")
    yield jo.pays(maya, dollars(400), on=paid_on, id=rent_payment.id).recorded_by(
        maya, at=recorded_at
    )

    yield expect(
        jo.is_settled(),
        maya.is_settled(),
        group.suggests(),
        rent_payment.was_paid_on(paid_on),
        rent_payment.was_recorded_by(maya, at=recorded_at),
    )


lin, ari, pat = member("Lin", id=1), member("Ari", id=2), member("Pat", id=3)


@scenario(
    id="payments.recording.third_member_records_transfer",
    start=circle("Club", members=(lin, ari, pat)),
)
def case_third_member_records_transfer() -> Steps:
    """A member can record a payment between two other members.

    Lin sends $10 to Ari for a ticket. Pat records the payment and stays settled.
    """
    ticket_payment = payment("ticket-payment")
    yield ari.pays_for("ticket", dollars(18), on=day("2026-05-01"), split={lin: 1}).recorded_by(
        ari, at=instant("2026-05-01 13:00Z")
    )
    yield expect(lin.owes(dollars(18)))

    yield lin.pays(ari, dollars(10), on=day("2026-05-01"), id=ticket_payment.id).recorded_by(
        pat, at=instant("2026-05-01 14:00Z")
    )
    yield expect(
        ticket_payment.was_recorded_by(pat),
        lin.owes(dollars(8)),
        ari.can_collect(dollars(8)),
        pat.is_settled(),
    )


@scenario(id="payments.two_identical_amounts", start=circle("Home", members=(maya, jo)))
def case_two_twenty_dollar_payments() -> Steps:
    """Jo sends $20 twice. A retry of the first entry leaves the second $20 due."""
    saturday = day("2026-11-07")
    noon = instant("2026-11-07 12:00Z")
    ticket = maya.pays_for("ticket", dollars(40), on=saturday, split={jo: 1}).recorded_by(
        maya, at=noon
    )
    yield ticket

    first = jo.pays(maya, dollars(20), on=saturday, id="first").recorded_by(jo, at=noon)
    yield first
    yield first.expect_rejection(because="Duplicate payment ID in this circle.")
    yield expect(
        group.has_history(ticket, first),
        jo.owes(dollars(20)),
    )

    second = jo.pays(maya, dollars(20), on=saturday, id="second").recorded_by(
        jo, at=instant("2026-11-07 18:00Z")
    )
    yield second
    yield expect(
        group.has_history(ticket, first, second),
        group.everyone_is_settled(),
    )
