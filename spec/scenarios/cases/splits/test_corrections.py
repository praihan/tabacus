from scenarios.casebook import (
    Scenario,
    bill,
    dollars,
    equal_shares,
    expect,
    group,
    member,
    transfer,
)
from scenarios.fixtures.household import jo, maya
from scenarios.fixtures.rent import (
    rent,
    rent_payment,
    september_bill,
    september_rent_terms,
    settled_september_rent,
)

case_correct_settled_rent = Scenario(
    id="splits.correct_settled_rent",
    title="Correcting September rent to equal shares leaves Jo owing $100",
    start=settled_september_rent,
    steps=(
        expect(jo).is_settled(),
        expect(maya).is_settled(),
        expect(group).suggests(),
        expect(september_bill).has_shares({maya: dollars(600), jo: dollars(400)}),
        expect(rent_payment).was_paid_on("2026-09-29"),
        expect(rent_payment).was_recorded_by(jo, at="2026-10-01T17:00:00Z"),
        september_rent_terms.correct_to(equal_shares(maya, jo)).recorded_by(
            maya, at="2026-11-03T18:15:00Z"
        ),
        expect(jo).owes(dollars(100)),
        expect(maya).can_collect(dollars(100)),
        expect(rent_payment).has_amount(dollars(400)),
        expect(september_bill).has_shares({maya: dollars(500), jo: dollars(500)}),
        expect(group).suggests(transfer(jo, maya, dollars(100))),
    ),
)

october_bill = bill("october-rent")
october_terms = rent.definition("rent-october")

case_correction_stops_at_next_definition = Scenario(
    id="splits.correction_stops_at_next_definition",
    title="Correcting September rent leaves October's agreement in effect",
    start=settled_september_rent,
    steps=(
        october_terms.starts_on("2026-10-01", shares={maya: 1, jo: 3}).recorded_by(
            jo, at="2026-10-01T18:00:00Z"
        ),
        maya.covers_bill(october_bill.id, dollars(1_000), on="2026-10-01", split=rent).recorded_by(
            maya, at="2026-10-01T19:00:00Z"
        ),
        expect(october_bill).has_shares({maya: dollars(250), jo: dollars(750)}),
        expect(jo).owes(dollars(750)),
        september_rent_terms.correct_to(equal_shares(maya, jo)).recorded_by(
            maya, at="2026-11-03T18:15:00Z"
        ),
        expect(october_bill).uses_definition(october_terms),
        expect(october_bill).has_shares({maya: dollars(250), jo: dollars(750)}),
        expect(september_bill).has_shares({maya: dollars(500), jo: dollars(500)}),
        expect(jo).owes(dollars(850)),
    ),
)

guest = member("Guest", id=99)
case_rejected_edit_preserves_settlement = Scenario(
    id="splits.rejected_edit_preserves_settlement",
    title="Adding an outsider to the split is rejected and the settled rent stands",
    start=settled_september_rent,
    steps=(
        expect(group).rejects(
            lambda: september_rent_terms.correct_to(equal_shares(maya, guest)).recorded_by(
                maya, at="2026-11-03T18:15:00Z"
            ),
            because="Every split participant must belong to the circle.",
        ),
        expect(group).has_edit_count(3),
        expect(september_bill).has_shares({maya: dollars(600), jo: dollars(400)}),
        expect(jo).is_settled(),
        expect(maya).is_settled(),
        expect(group).suggests(),
    ),
)
