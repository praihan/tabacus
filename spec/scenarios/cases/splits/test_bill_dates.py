from scenarios.casebook import (
    Scenario,
    bill,
    circle,
    dollars,
    equal_shares,
    expect,
    group,
    member,
    named_split,
)
from scenarios.fixtures.household import maya
from scenarios.fixtures.rent import rent, september_rent_agreed

ana, ben = member("Ana", id=1), member("Ben", id=2)
studio = circle("Studio", members=(ana, ben))
studio_costs = named_split("studio-costs")
may_terms, june_terms = studio_costs.definition("may"), studio_costs.definition("june")
may_bill, june_bill = bill("may-visit"), bill("june-visit")

case_backdated_bill = Scenario(
    id="splits.backdated_bill_uses_effective_terms",
    title="A May bill entered after a June bill still uses May's agreement",
    start=studio,
    steps=(
        may_terms.starts_on("2026-05-01", shares={ana: 2, ben: 1}).recorded_by(
            ana, at="2026-05-01T14:00:00Z"
        ),
        june_terms.starts_on("2026-06-01", shares=equal_shares(ana, ben)).recorded_by(
            ben, at="2026-06-01T14:00:00Z"
        ),
        ana.covers_bill(june_bill.id, dollars(90), on="2026-06-01", split=studio_costs).recorded_by(
            ana, at="2026-06-01T17:00:00Z"
        ),
        ana.covers_bill(may_bill.id, dollars(90), on="2026-05-31", split=studio_costs).recorded_by(
            ana, at="2026-06-02T17:00:00Z"
        ),
        expect(may_bill).uses_definition(may_terms),
        expect(may_bill).has_shares({ana: dollars(60), ben: dollars(30)}),
        expect(june_bill).uses_definition(june_terms),
        expect(june_bill).has_shares({ana: dollars(45), ben: dollars(45)}),
    ),
)

case_no_definition_on_bill_date = Scenario(
    id="splits.rejection_identifies_each_backdated_bill",
    title="Each rejected bill names its own ID, split, and bill date",
    start=september_rent_agreed,
    steps=(
        expect(group).rejects(
            lambda: maya.covers_bill(
                "cabin-32", dollars(100), on="2026-08-31", split=rent
            ).recorded_by(maya, at="2026-09-02T17:00:00Z"),
            because="Bill 'cabin-32' uses split 'rent', which has no definition on or before 2026-08-31.",
        ),
        expect(group).rejects(
            lambda: maya.covers_bill(
                "cabin-33", dollars(100), on="2026-08-31", split=rent
            ).recorded_by(maya, at="2026-09-02T17:01:00Z"),
            because="Bill 'cabin-33' uses split 'rent', which has no definition on or before 2026-08-31.",
        ),
        expect(group).has_edit_count(1),
    ),
)
