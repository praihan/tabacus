"""Any group member can record a payment between its members."""

from casebook import Steps, circle, dollars, expect, group, member, payment, scenario
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import september_rent_due


@scenario(id="payments.recipient_records_rent", start=september_rent_due)
def case_recipient_records_rent() -> Steps:
    """Maya can record the rent payment she received from Jo."""
    yield expect(jo).owes(dollars(400))

    rent_payment = payment("jo-paid-september-rent")
    yield jo.pays(maya, dollars(400), on="2026-09-29", id=rent_payment.id).recorded_by(
        maya, at="2026-10-01T17:00:00Z"
    )

    yield expect(jo).is_settled()
    yield expect(maya).is_settled()
    yield expect(group).suggests()
    yield expect(rent_payment).was_paid_on("2026-09-29")
    yield expect(rent_payment).was_recorded_by(maya, at="2026-10-01T17:00:00Z")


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
    yield ari.pays_for("ticket", dollars(18), on="2026-05-01", split={lin: 1}).recorded_by(
        ari, at="2026-05-01T13:00:00Z"
    )
    yield expect(lin).owes(dollars(18))

    yield lin.pays(ari, dollars(10), on="2026-05-01", id=ticket_payment.id).recorded_by(
        pat, at="2026-05-01T14:00:00Z"
    )
    yield expect(ticket_payment).was_recorded_by(pat)
    yield expect(lin).owes(dollars(8))
    yield expect(ari).can_collect(dollars(8))
    yield expect(pat).is_settled()
