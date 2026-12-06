from scenarios.casebook import Scenario, expect, group
from scenarios.fixtures.household import home, jo, maya
from scenarios.fixtures.rent import september_rent_terms

case_participants_need_positive_shares = Scenario(
    id="splits.participants_need_positive_shares",
    title="A named agreement needs at least one participant and a positive weight for each",
    start=home,
    steps=(
        expect(group).rejects(
            lambda: september_rent_terms.starts_on("2026-09-01", shares={}).recorded_by(
                maya, at="2026-09-01T16:00:00Z"
            ),
            because="A named split needs at least one participant.",
        ),
        expect(group).rejects(
            lambda: september_rent_terms.starts_on(
                "2026-09-01", shares={jo: 0, maya: 2}
            ).recorded_by(maya, at="2026-09-01T16:01:00Z"),
            because="A share weight must be a positive whole number.",
        ),
        expect(group).has_history(),
    ),
)
