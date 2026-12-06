from scenarios.casebook import Fixture, Scenario, circle, dollars, expect, group, member, transfer

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev = member("Cy", id=3), member("Dev", id=4)
club = circle("Club", members=(dev, cy, bo, ana))

dev_advanced_one_dollar = Fixture(
    id="club.dev_advanced_one_dollar",
    title="Dev advanced Ana one dollar in Club",
    start=club,
    steps=(
        dev.pays(ana, dollars(1), on="2026-05-01", id="dev-advance").recorded_by(
            dev, at="2026-05-01T10:00:00Z"
        ),
    ),
)

case_fewest_transfers = Scenario(
    id="settlement.fewest_transfers",
    title="Pairing Ana with Dev and Bo with Cy clears the group in two payments",
    start=dev_advanced_one_dollar,
    steps=(
        cy.pays(bo, dollars(2), on="2026-05-01", id="cy-advance").recorded_by(
            cy, at="2026-05-01T11:00:00Z"
        ),
        expect(group).suggests(transfer(ana, dev, dollars(1)), transfer(bo, cy, dollars(2))),
    ),
)

case_member_ids_break_ties = Scenario(
    id="settlement.member_ids_break_ties",
    title="When plans are equally short, Ana pairs with the lower-ID creditor",
    start=dev_advanced_one_dollar,
    steps=(
        cy.pays(bo, dollars(1), on="2026-05-01", id="cy-advance").recorded_by(
            cy, at="2026-05-01T11:00:00Z"
        ),
        expect(group).suggests(transfer(ana, cy, dollars(1)), transfer(bo, dev, dollars(1))),
    ),
)
