"""The recorder can have another $30 payment involving one of the same friends.

Related design

- [Who may record a payment](../../design/payments.md#recording)
- [How payments change balances](../../design/balances.md#calculation)
"""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    expect,
    expense,
    group,
    instant,
    member,
    payment,
    scenario,
    suggested_payment,
)

ana, bo, cy = (member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy"), 1))
concert = circle("Concert", members=(ana, bo, cy))
tickets = expense("tickets")
saturday = day("2026-10-10")
noon = instant("2026-10-10 12:00Z")
seats = {ana: 1, bo: 2, cy: 1}
shares = tickets.has_shares({ana: dollars(30), bo: dollars(60), cy: dollars(30)})
sent = bo.pays(cy, dollars(30), on=saturday, id="paid-cy").recorded_by(
    ana, at=instant("2026-10-10 14:00Z")
)
record = (
    payment("paid-cy").was_recorded_by(ana),
    group.has_payment_count(1),
    group.has_payment_total(dollars(30), sender=bo, recipient=cy),
)
bo_to_cy = suggested_payment(bo, cy, dollars(30))


@scenario(id="payments.recorder_owes", start=concert)
def case_recorder_owes() -> Steps:
    """Ana records Bo's $30 to Cy. She still owes Cy $30 for her own ticket."""
    cards = {bo: dollars(30), cy: dollars(90)}
    yield tickets.charge(dollars(120), on=saturday, contributions=cards, split=seats).recorded_by(
        cy, at=noon
    )
    ana_to_cy = suggested_payment(ana, cy, dollars(30))
    yield expect(
        shares,
        ana.owes(dollars(30)),
        bo.owes(dollars(30)),
        cy.can_collect(dollars(60)),
        group.suggests(ana_to_cy, bo_to_cy),
    )
    yield sent.focus_on(ana)
    yield expect(
        *record,
        ana.owes(dollars(30)),
        bo.is_settled(),
        cy.can_collect(dollars(30)),
        group.suggests(ana_to_cy),
    )


@scenario(id="payments.recorder_collects", start=concert)
def case_recorder_collects() -> Steps:
    """Ana records Bo's $30 to Cy. Bo still needs to send her the other $30."""
    cards = {ana: dollars(60), cy: dollars(60)}
    yield tickets.charge(dollars(120), on=saturday, contributions=cards, split=seats).recorded_by(
        cy, at=noon
    )
    bo_to_ana = suggested_payment(bo, ana, dollars(30))
    yield expect(
        shares,
        ana.can_collect(dollars(30)),
        bo.owes(dollars(60)),
        cy.can_collect(dollars(30)),
        group.suggests(bo_to_ana, bo_to_cy),
    )
    yield sent.focus_on(ana)
    yield expect(
        *record,
        ana.can_collect(dollars(30)),
        bo.owes(dollars(30)),
        cy.is_settled(),
        group.suggests(bo_to_ana),
    )
