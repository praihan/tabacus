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
    named_split,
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


jo = member("Jo", id=4)
cabin = circle("Cabin", members=(maya, jo))
lodging = expense("lodging")
nights = named_split("nights")
weekend = nights.definition("weekend")
cards = {maya: dollars(600), jo: dollars(600)}
two_each = weekend.starts_on(friday, weights={maya: 2, jo: 2}).recorded_by(
    maya, at=instant("2026-12-11 12:00Z")
)
receipt = lodging.charge(dollars(1200), on=friday, paid_by=cards, split=nights).recorded_by(
    jo, at=instant("2026-12-11 13:00Z")
)
checkout = instant("2026-12-14 10:00Z")
maya_corrects = weekend.correct_to({maya: 3, jo: 2}).recorded_by(maya, at=checkout)
jo_corrects = weekend.correct_to({maya: 2, jo: 3}).recorded_by(jo, at=checkout)
both_correct = weekend.correct_to({maya: 3, jo: 3}).recorded_by(jo, at=checkout)
unchanged = expect(
    lodging.has_contributions(cards),
    lodging.uses_definition(weekend),
    group.has_payment_count(0),
    group.has_payment_total(dollars(0)),
)
halves = expect(lodging.has_shares(cards), group.everyone_is_settled(), group.suggests())
maya_more = expect(
    lodging.has_shares({maya: dollars(720), jo: dollars(480)}),
    maya.owes(dollars(120)),
    jo.can_collect(dollars(120)),
    group.suggests(transfer(maya, jo, dollars(120))),
)
jo_more = expect(
    lodging.has_shares({maya: dollars(480), jo: dollars(720)}),
    jo.owes(dollars(120)),
    maya.can_collect(dollars(120)),
    group.suggests(transfer(jo, maya, dollars(120))),
)


def booking() -> Steps:
    """The original weights and the real three nights each give equal shares."""
    yield two_each
    yield receipt
    yield unchanged
    yield halves


@scenario(id="nights.jo_last", start=cabin)
def case_jo_last() -> Steps:
    """Jo submits two nights for Maya and three for herself. She owes Maya $120."""
    yield from booking()
    yield maya_corrects
    yield maya_more
    yield jo_corrects.focus_on(jo)
    yield jo_more
    yield unchanged
    yield expect(group.has_history(two_each, receipt, maya_corrects, jo_corrects))


@scenario(id="nights.maya_last", start=cabin)
def case_maya_last() -> Steps:
    """The very same corrections in reverse order leave Jo collecting $120."""
    yield from booking()
    yield jo_corrects
    yield jo_more
    yield maya_corrects.focus_on(jo)
    yield maya_more
    yield unchanged
    yield expect(group.has_history(two_each, receipt, jo_corrects, maya_corrects))


@scenario(id="nights.both", start=cabin)
def case_both_three() -> Steps:
    """Jo keeps Maya's revised number when submitting hers. Neither owes a payment."""
    yield from booking()
    yield maya_corrects
    yield maya_more
    yield both_correct.focus_on(jo)
    yield halves
    yield unchanged
    yield expect(group.has_history(two_each, receipt, maya_corrects, both_correct))


@scenario(id="nights.earlier_clock", start=cabin)
def case_earlier_clock() -> Steps:
    """The last submission wins even if its supplied clock reads one microsecond earlier."""
    yield from booking()
    yield maya_corrects
    yield maya_more
    earlier = weekend.correct_to({maya: 2, jo: 3}).recorded_by(
        jo, at=instant("2026-12-14 09:59:59.999999Z")
    )
    yield earlier.focus_on(
        jo, note="Jo's timestamp is just before Maya's. Her correction arrived second."
    )
    yield jo_more
    yield unchanged
    yield expect(group.has_history(two_each, receipt, maya_corrects, earlier))


@scenario(id="delivery.one_card_amount", start=home)
def case_one_card_amount() -> Steps:
    """A single $90 card amount cannot cover the $100 delivery.

    Cy corrects both the amount and the payer in one edit. He must
    account for the entire receipt even when he is the only payer.
    """
    yield from friday_receipt()
    unchanged_order = expect(
        group.has_history(first, reimbursement),
        delivery.has_contributions({maya: dollars(80)}),
        delivery.has_shares({maya: dollars(40), bo: dollars(40)}),
        group.everyone_is_settled(),
        group.suggests(),
    )
    yield (
        delivery.correct_charge(dollars(100), paid_by={})
        .recorded_by(cy, at=noon)
        .expect_rejection(because="An expense needs at least one payer.")
        .with_note("Cy supplies a replacement allocation with no payers.")
    )
    yield unchanged_order
    yield (
        delivery.correct_charge(dollars(100), paid_by={cy: dollars(90)})
        .recorded_by(cy, at=noon)
        .expect_rejection(
            because="Payer amounts total 9000 cents. The expense charge is 10000 cents."
        )
    )
    yield unchanged_order

    receipt = delivery.correct_charge(dollars(100), paid_by={cy: dollars(100)}).recorded_by(
        cy, at=noon
    )
    yield receipt.focus_on(cy)
    yield both_corrections_stand
    yield expect(
        maya.owes(dollars(90)),
        bo.owes(dollars(10)),
        group.has_history(first, reimbursement, receipt),
    )
