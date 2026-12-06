from scenarios.casebook import Scenario, dollars, expect, group
from scenarios.fixtures.household import jo, maya
from scenarios.fixtures.rent import jo_pays_rent, rent_payment, september_rent_due

case_recipient_records_rent = Scenario(
    id="payments.recipient_records_rent",
    title="Maya can record the rent payment she received from Jo",
    start=september_rent_due,
    steps=(
        expect(jo).owes(dollars(400)),
        jo_pays_rent.recorded_by(maya, at="2026-10-01T17:00:00Z"),
        expect(jo).is_settled(),
        expect(maya).is_settled(),
        expect(group).suggests(),
        expect(rent_payment).was_paid_on("2026-09-29"),
        expect(rent_payment).was_recorded_by(maya, at="2026-10-01T17:00:00Z"),
    ),
)
