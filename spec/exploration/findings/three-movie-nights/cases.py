"""Three receipts offset each other. A late payment then reopens the balance.

Related design

- [Current member balances](../../../design/balances.md#calculation)
- [Planning from net balances](../../../design/settlement.md#plans)
"""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    expense,
    group,
    instant,
    member,
    payment,
    scenario,
    transfer,
)

ana, bo, cy = member("Ana", id=1), member("Bo", id=2), member("Cy", id=3)


@scenario(id="settlement.three_movie_nights", start=circle("Movies", members=(ana, bo, cy)))
def case_three_movie_nights() -> Steps:
    """The tickets balance until Ana records the $15 that Cy sent her a week earlier."""

    yield ana.pays_for(
        "comedy", dollars(30), on=day("2026-10-02"), split=equal_shares(ana, bo)
    ).recorded_by(ana, at=instant("2026-10-02 18:00Z"))
    yield expect(group.suggests(transfer(bo, ana, dollars(15))))

    yield bo.pays_for(
        "thriller", dollars(30), on=day("2026-10-09"), split=equal_shares(bo, cy)
    ).recorded_by(bo, at=instant("2026-10-09 18:00Z"))
    yield expect(
        ana.can_collect(dollars(15)),
        bo.is_settled(),
        cy.owes(dollars(15)),
        group.suggests(transfer(cy, ana, dollars(15))),
    )

    yield (
        cy.pays_for("drama", dollars(30), on=day("2026-10-16"), split=equal_shares(cy, ana))
        .recorded_by(cy, at=instant("2026-10-16 18:00Z"))
        .focus_on(cy)
    )
    yield expect(
        expense("drama").has_shares({cy: dollars(15), ana: dollars(15)}),
        group.has_payment_count(0),
        group.everyone_is_settled(),
        group.suggests(),
    )

    # Cy followed the second week's suggestion. Ana enters that payment a week late.
    yield cy.pays(ana, dollars(15), on=day("2026-10-09"), id="tickets").recorded_by(
        ana, at=instant("2026-10-16 21:00Z")
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(dollars(15), sender=cy, recipient=ana),
        payment("tickets").was_paid_on(day("2026-10-09")),
        ana.owes(dollars(15)),
        bo.is_settled(),
        cy.can_collect(dollars(15)),
        group.suggests(transfer(ana, cy, dollars(15))),
    )
