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


@scenario(id="settlement.actual_recipient_differs", start=circle("Weekend", members=(ana, bo, cy)))
def case_cy_pays_bo_instead() -> Steps:
    """Cy pays Bo instead of Ana. Bo now owes Ana the money."""
    saturday = day("2026-11-07")
    noon = instant("2026-11-07 12:00Z")
    yield ana.pays_for("cabin", dollars(30), on=saturday, split={bo: 1}).recorded_by(ana, at=noon)
    yield bo.pays_for("car", dollars(30), on=saturday, split={cy: 1}).recorded_by(bo, at=noon)
    yield expect(bo).is_settled()
    yield expect(group).suggests(transfer(cy, ana, dollars(30)))

    yield cy.pays(bo, dollars(30), on=saturday, id="car-payment").recorded_by(
        cy, at=instant("2026-11-07 18:00Z")
    )
    yield expect(cy).is_settled()
    yield expect(bo).owes(dollars(30))
    yield expect(group).suggests(transfer(bo, ana, dollars(30)))


@scenario(id="settlement.amount_breaks_the_last_tie", start=club)
def case_same_first_pair_different_amounts() -> Steps:
    """Two shortest plans start with Ana paying Cy. The $10 first transfer wins.

    If Ana sent Cy $20, Bo could pay Cy and Dev $10 each. Both plans take three payments.
    """
    saturday = day("2026-11-07")
    noon = instant("2026-11-07 12:00Z")
    yield cy.pays_for("supplies", dollars(30), on=saturday, split={ana: 1, bo: 2}).recorded_by(
        cy, at=noon
    )
    yield dev.pays_for("postage", dollars(10), on=saturday, split={ana: 1}).recorded_by(
        dev, at=noon
    )

    yield expect(group).has_balances(
        {
            ana: dollars(-20),
            bo: dollars(-20),
            cy: dollars(30),
            dev: dollars(10),
        }
    )
    yield expect(group).suggests(
        transfer(ana, cy, dollars(10)),
        transfer(ana, dev, dollars(10)),
        transfer(bo, cy, dollars(20)),
    )
