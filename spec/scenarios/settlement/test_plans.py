"""Suggest the fewest payments that settle the Circle.

For equally short plans, compare the sorted transfers by sender ID, recipient ID, then cents.
The lower value at the first difference wins.

Related design

- [Constructing settlement plans](../../design/settlement.md#plans)
- [Breaking ties](../../design/settlement.md#ties)
- [Changes to suggested recipients](../../design/settlement.md#recipients)
"""

from casebook import (
    ActionStep,
    Money,
    Steps,
    circle,
    day,
    dollars,
    expect,
    group,
    instant,
    member,
    scenario,
    transfer,
)

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev = member("Cy", id=3), member("Dev", id=4)
club = circle("Club", members=(dev, cy, bo, ana))
lunch_day = day("2026-10-10")


@scenario(id="settlement.fewest_transfers", start=club)
def case_fewest_transfers() -> Steps:
    """Pairing Ana with Dev and Bo with Cy clears the group in two payments."""
    yield dev.pays(ana, dollars(1), on=day("2026-05-01"), id="dev-advance").recorded_by(
        dev, at=instant("2026-05-01 10:00Z")
    )
    yield cy.pays(bo, dollars(2), on=day("2026-05-01"), id="cy-advance").recorded_by(
        cy, at=instant("2026-05-01 11:00Z")
    )

    yield expect(group.suggests(transfer(ana, dev, dollars(1)), transfer(bo, cy, dollars(2))))


@scenario(id="settlement.member_ids_break_ties", start=club)
def case_member_ids_break_ties() -> Steps:
    """When plans are equally short, Ana pairs with the lower-ID creditor."""
    yield dev.pays(ana, dollars(1), on=day("2026-05-01"), id="dev-advance").recorded_by(
        dev, at=instant("2026-05-01 10:00Z")
    )
    yield cy.pays(bo, dollars(1), on=day("2026-05-01"), id="cy-advance").recorded_by(
        cy, at=instant("2026-05-01 11:00Z")
    )

    yield expect(group.suggests(transfer(ana, cy, dollars(1)), transfer(bo, dev, dollars(1))))


def _coffee_and_lunch() -> Steps:
    yield dev.pays_for("coffee", dollars(10), on=lunch_day, split={ana: 1}).recorded_by(
        dev, at=instant("2026-10-10 09:00Z")
    )
    yield cy.pays_for("lunch", dollars(20), on=lunch_day, split={bo: 1}).recorded_by(
        cy, at=instant("2026-10-10 12:00Z")
    )
    yield expect(group.suggests(transfer(ana, dev, dollars(10)), transfer(bo, cy, dollars(20))))


def pay_toward_lunch(amount: Money, *, id: str) -> ActionStep:
    action = bo.pays(cy, amount, on=lunch_day, id=id).recorded_by(
        bo, at=instant("2026-10-10 13:00Z")
    )
    return action.expect(ana.owes(dollars(10)))


@scenario(id="settlement.below_half_keeps_recipients", start=club)
def case_below_half_keeps_recipients() -> Steps:
    """Bo pays $9 of his $20 lunch bill and Tabacus still suggests Ana pay Dev for coffee.

    Bo still owes $11. Only the original pairing settles everyone in two payments.
    """
    yield from _coffee_and_lunch()
    yield pay_toward_lunch(dollars(9), id="part")
    yield expect(group.suggests(transfer(ana, dev, dollars(10)), transfer(bo, cy, dollars(11))))


@scenario(id="settlement.half_payment_changes_both_recipients", start=club)
def case_half_payment_changes_both_recipients() -> Steps:
    """Bo pays $10 of his $20 lunch bill and Ana’s suggested recipient changes to Cy.

    Either pairing now settles everyone in two payments. Ana comes first by ID,
    so the tie-break pairs her with Cy, the lower-ID recipient. Giving Dev priority
    as the earlier suggestion would make the plan depend on payment history.
    """
    yield from _coffee_and_lunch()
    yield pay_toward_lunch(dollars(10), id="half")
    yield expect(group.suggests(transfer(ana, cy, dollars(10)), transfer(bo, dev, dollars(10))))


@scenario(id="settlement.actual_recipient_differs", start=circle("Weekend", members=(ana, bo, cy)))
def case_cy_pays_bo_instead() -> Steps:
    """Cy pays Bo instead of Ana. Bo now owes Ana the money."""
    saturday = day("2026-11-07")
    noon = instant("2026-11-07 12:00Z")
    yield ana.pays_for("cabin", dollars(30), on=saturday, split={bo: 1}).recorded_by(ana, at=noon)
    yield bo.pays_for("car", dollars(30), on=saturday, split={cy: 1}).recorded_by(bo, at=noon)
    yield expect(
        bo.is_settled(),
        group.suggests(transfer(cy, ana, dollars(30))),
    )

    yield cy.pays(bo, dollars(30), on=saturday, id="car-payment").recorded_by(
        cy, at=instant("2026-11-07 18:00Z")
    )
    yield expect(
        cy.is_settled(),
        bo.owes(dollars(30)),
        group.suggests(transfer(bo, ana, dollars(30))),
    )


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

    yield expect(
        group.has_balances(
            {
                ana: dollars(-20),
                bo: dollars(-20),
                cy: dollars(30),
                dev: dollars(10),
            }
        ),
        group.suggests(
            transfer(ana, cy, dollars(10)),
            transfer(ana, dev, dollars(10)),
            transfer(bo, cy, dollars(20)),
        ),
    )
