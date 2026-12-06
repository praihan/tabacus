from scenarios.casebook import Scenario, dollars, expect, group
from scenarios.fixtures.household import home, jo, maya

case_self_payment = Scenario(
    id="payments.self_payment_rejected",
    title="Recording a payment to yourself is rejected",
    start=home,
    steps=(
        expect(group).rejects(
            lambda: maya.pays(maya, dollars(1), on="2026-09-01", id="self").recorded_by(
                maya, at="2026-09-01T12:00:00Z"
            ),
            because="A payment needs two distinct members.",
        ),
        expect(group).has_history(),
    ),
)

case_nonpositive_payment = Scenario(
    id="payments.nonpositive_amount_rejected",
    title="Both zero and negative payments are rejected",
    start=home,
    steps=(
        expect(group).rejects(
            lambda: jo.pays(maya, 0, on="2026-09-01", id="zero").recorded_by(
                jo, at="2026-09-01T12:00:00Z"
            ),
            because="A payment amount must be a positive number of whole cents.",
        ),
        expect(group).rejects(
            lambda: jo.pays(maya, -1, on="2026-09-01", id="negative").recorded_by(
                jo, at="2026-09-01T12:01:00Z"
            ),
            because="A payment amount must be a positive number of whole cents.",
        ),
        expect(group).has_history(),
    ),
)
