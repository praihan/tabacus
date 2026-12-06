from scenarios.casebook import Scenario, bill, dollars, expect, group
from scenarios.fixtures.household import jo, maya
from scenarios.fixtures.rent import rent, september_rent_agreed

free_bill = bill("free-rent")

case_zero_cost = Scenario(
    id="expenses.zero_cost",
    title="A zero-cost bill gives each participant a zero share",
    start=september_rent_agreed,
    steps=(
        maya.covers_bill(free_bill.id, 0, on="2026-09-01", split=rent).recorded_by(
            maya, at="2026-09-01T18:00:00Z"
        ),
        expect(free_bill).has_shares({maya: 0, jo: 0}),
        expect(group).has_balances({maya: 0, jo: 0}),
        expect(group).suggests(),
    ),
)

case_negative_charge = Scenario(
    id="expenses.negative_charge_rejected",
    title="A negative merchant charge cannot be entered as a bill",
    start=september_rent_agreed,
    steps=(
        expect(group).rejects(
            lambda: maya.covers_bill(
                "negative", -dollars(1), on="2026-09-01", split=rent
            ).recorded_by(maya, at="2026-09-01T18:00:00Z"),
            because="A bill total must be a nonnegative number of whole cents.",
        ),
        expect(group).has_edit_count(1),
    ),
)
