"""Observed effects of a payer correction carrying an older receipt total."""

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

maya, bo, cy = member("Maya", id=1), member("Bo", id=2), member("Cy", id=3)
home = circle("Household", members=(maya, bo, cy))
delivery = expense("delivery")
friday = day("2026-12-11")
noon = instant("2026-12-12 12:00Z")
first = maya.pays_for("delivery", dollars(80), on=friday, split=equal_shares(maya, bo)).recorded_by(
    bo, at=instant("2026-12-11 12:00Z")
)
reimbursement = bo.pays(maya, dollars(40), on=friday, id="bo-to-maya").recorded_by(
    bo, at=instant("2026-12-11 18:00Z")
)
change_total = delivery.correct_charge(dollars(100)).recorded_by(maya, at=noon)
change_payer_at_80 = delivery.correct_charge(dollars(80), paid_by=cy).recorded_by(cy, at=noon)
change_payer_at_100 = delivery.correct_charge(dollars(100), paid_by=cy).recorded_by(cy, at=noon)


def friday_receipt() -> Steps:
    yield first
    yield reimbursement
    yield expect(group.everyone_is_settled())


both_corrections_stand = expect(
    cy.can_collect(dollars(100)),
    delivery.has_contributions({cy: dollars(100)}),
    delivery.has_shares({maya: dollars(50), bo: dollars(50)}),
    payment("bo-to-maya").has_amount(dollars(40)),
    group.suggests(transfer(maya, cy, dollars(90)), transfer(bo, cy, dollars(10))),
)


@scenario(id="delivery.stale_payer_edit_after_amount", start=home)
def case_stale_payer_edit() -> Steps:
    """Cy submits Friday's total with his payer change and $20 disappears from the current bill."""
    yield from friday_receipt()
    yield change_total.with_note("The corrected receipt now totals $100.")
    yield expect(delivery.has_contributions({maya: dollars(100)}))
    yield change_payer_at_80.focus_on(
        cy, note="Changing the payer with the old total removes $20 from the bill."
    )
    yield expect(
        group.has_history(first, reimbursement, change_total, change_payer_at_80),
        delivery.has_contributions({cy: dollars(80)}),
        delivery.has_shares({maya: dollars(40), bo: dollars(40)}),
        bo.is_settled(),
        group.suggests(transfer(maya, cy, dollars(80))),
        cy.can_collect(dollars(80)),
    )
    yield maya.pays(cy, dollars(80), on=day("2026-12-12"), id="repay-cy").recorded_by(
        maya, at=instant("2026-12-12 13:00Z")
    )
    yield expect(group.everyone_is_settled(), group.has_payment_total(dollars(80), recipient=cy))
    yield delivery.correct_charge(dollars(100)).recorded_by(cy, at=instant("2026-12-12 14:00Z"))
    yield expect(
        group.suggests(transfer(maya, cy, dollars(10)), transfer(bo, cy, dollars(10))),
        cy.can_collect(dollars(20)),
    )


@scenario(id="delivery.amount_edit_after_payer", start=home)
def case_amount_last() -> Steps:
    """The same two entries in reverse acceptance order leave Cy collecting $100."""
    yield from friday_receipt()
    yield change_payer_at_80
    yield change_total
    yield expect(group.has_history(first, reimbursement, change_payer_at_80, change_total))
    yield both_corrections_stand


@scenario(id="delivery.payer_edit_uses_current_total", start=home)
def case_current_payer_edit() -> Steps:
    """Submitting the current $100 with Cy's edit preserves both corrections."""
    yield from friday_receipt()
    yield change_total.with_note("The corrected receipt now totals $100.")
    yield change_payer_at_100.focus_on(
        cy, note="Keeping the corrected total preserves the full $100 due to Cy."
    )
    yield expect(group.has_history(first, reimbursement, change_total, change_payer_at_100))
    yield both_corrections_stand


@scenario(id="delivery.stale_payer_edit_after_decrease", start=home)
def case_final_receipt_lower() -> Steps:
    """With a $60 final charge, collecting the stale $80 leaves Cy owing $10 to each friend."""
    yield from friday_receipt()
    yield delivery.correct_charge(dollars(60)).recorded_by(maya, at=noon)
    yield change_payer_at_80
    yield expect(group.suggests(transfer(maya, cy, dollars(80))))
    yield maya.pays(cy, dollars(80), on=day("2026-12-12"), id="repay-cy").recorded_by(
        maya, at=instant("2026-12-12 13:00Z")
    )
    yield expect(group.everyone_is_settled())
    yield delivery.correct_charge(dollars(60)).recorded_by(cy, at=instant("2026-12-12 14:00Z"))
    yield expect(group.suggests(transfer(cy, maya, dollars(10)), transfer(cy, bo, dollars(10))))
