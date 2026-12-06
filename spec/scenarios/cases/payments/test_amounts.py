from scenarios.casebook import Scenario, dollars, expect, group, transfer
from scenarios.fixtures.household import jo, maya
from scenarios.fixtures.rent import september_rent_due

case_partial_payment = Scenario(
    id="payments.partial_rent",
    title="Paying $250 toward $400 of rent leaves $150 due",
    start=september_rent_due,
    steps=(
        jo.pays(maya, dollars(250), on="2026-09-29", id="part-rent").recorded_by(
            jo, at="2026-09-29T17:00:00Z"
        ),
        expect(jo).owes(dollars(150)),
        expect(maya).can_collect(dollars(150)),
        expect(group).suggests(transfer(jo, maya, dollars(150))),
    ),
)

case_overpayment = Scenario(
    id="payments.rent_overpayment",
    title="Applying the full $420 to a $400 debt leaves Jo $20 to collect",
    start=september_rent_due,
    steps=(
        jo.pays(maya, dollars(420), on="2026-09-29", id="rent-plus-credit").recorded_by(
            jo, at="2026-09-29T17:00:00Z"
        ),
        expect(jo).can_collect(dollars(20)),
        expect(maya).owes(dollars(20)),
        expect(group).suggests(transfer(maya, jo, dollars(20))),
    ),
)
