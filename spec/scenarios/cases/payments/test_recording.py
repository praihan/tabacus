from scenarios.casebook import Steps, dollars, expect, group, payment, scenario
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
