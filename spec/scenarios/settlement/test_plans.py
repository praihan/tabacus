"""Suggest the fewest payments that settle the Circle.

For equally short plans, compare the sorted transfers by sender ID, recipient ID, then cents.
The lower value at the first difference wins.
"""

from casebook import Steps, circle, day, dollars, expect, group, instant, member, scenario, transfer

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev = member("Cy", id=3), member("Dev", id=4)
club = circle("Club", members=(dev, cy, bo, ana))


@scenario(id="settlement.fewest_transfers", start=club)
def case_fewest_transfers() -> Steps:
    """Pairing Ana with Dev and Bo with Cy clears the group in two payments."""
    yield dev.pays(ana, dollars(1), on=day("2026-05-01"), id="dev-advance").recorded_by(
        dev, at=instant("2026-05-01 10:00Z")
    )
    yield cy.pays(bo, dollars(2), on=day("2026-05-01"), id="cy-advance").recorded_by(
        cy, at=instant("2026-05-01 11:00Z")
    )

    yield expect(group).suggests(transfer(ana, dev, dollars(1)), transfer(bo, cy, dollars(2)))


@scenario(id="settlement.member_ids_break_ties", start=club)
def case_member_ids_break_ties() -> Steps:
    """When plans are equally short, Ana pairs with the lower-ID creditor."""
    yield dev.pays(ana, dollars(1), on=day("2026-05-01"), id="dev-advance").recorded_by(
        dev, at=instant("2026-05-01 10:00Z")
    )
    yield cy.pays(bo, dollars(1), on=day("2026-05-01"), id="cy-advance").recorded_by(
        cy, at=instant("2026-05-01 11:00Z")
    )

    yield expect(group).suggests(transfer(ana, cy, dollars(1)), transfer(bo, dev, dollars(1)))
