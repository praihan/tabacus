"""Correcting a dated split recalculates shares only for expenses that use that definition.

Recorded payments keep their amounts, even when a correction reopens a settled balance.

Related design

- [Changing a named split](../../design/splits.md#changes)
- [Reopening settled balances](../../design/balances.md#corrections)
"""

from casebook import (
    Steps,
    day,
    dollars,
    equal_shares,
    expect,
    expense,
    group,
    instant,
    member,
    scenario,
    transfer,
)
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import (
    rent,
    rent_payment,
    september_expense,
    september_rent_terms,
    settled_september_rent,
)

september_correction = september_rent_terms.correct_to(weights=equal_shares(maya, jo)).recorded_by(
    maya, at=instant("2026-11-03 18:15Z")
)


@scenario(id="splits.correct_settled_rent", start=settled_september_rent)
def case_correct_settled_rent() -> Steps:
    """Correcting September rent to equal shares leaves Jo owing $100."""
    yield expect(
        jo.is_settled(),
        maya.is_settled(),
        group.suggests(),
        september_expense.has_shares({maya: dollars(600), jo: dollars(400)}),
        rent_payment.was_paid_on(day("2026-09-29")),
        rent_payment.was_recorded_by(jo, at=instant("2026-10-01 17:00Z")),
    )

    yield september_correction.focus_on(jo)

    yield expect(
        jo.owes(dollars(100)),
        maya.can_collect(dollars(100)),
        rent_payment.has_amount(dollars(400)),
        september_expense.has_shares({maya: dollars(500), jo: dollars(500)}),
        group.suggests(transfer(jo, maya, dollars(100))),
    )


october_expense = expense("october-rent")
october_terms = rent.definition("rent-october")


@scenario(id="splits.correction_stops_at_next_definition", start=settled_september_rent)
def case_correction_stops_at_next_definition() -> Steps:
    """Correcting September rent leaves October's agreement in effect"""
    yield expect(
        september_expense.has_shares({maya: dollars(600), jo: dollars(400)}),
        rent_payment.has_amount(dollars(400)),
        jo.is_settled(),
    )

    yield october_terms.starts_on(day("2026-10-01"), weights={maya: 1, jo: 3}).recorded_by(
        jo, at=instant("2026-10-01 18:00Z")
    )
    yield maya.pays_for(
        october_expense.id, dollars(1_000), on=day("2026-10-01"), split=rent
    ).recorded_by(maya, at=instant("2026-10-01 19:00Z"))

    yield expect(
        october_expense.has_shares({maya: dollars(250), jo: dollars(750)}),
        jo.owes(dollars(750)),
    )

    yield september_correction.focus_on(jo)

    yield expect(
        october_expense.uses_definition(october_terms),
        october_expense.has_shares({maya: dollars(250), jo: dollars(750)}),
        september_expense.uses_definition(september_rent_terms),
        september_expense.has_shares({maya: dollars(500), jo: dollars(500)}),
        jo.owes(dollars(850)),
    )


guest = member("Guest", id=99)


@scenario(id="splits.rejected_edit_preserves_settlement", start=settled_september_rent)
def case_rejected_edit_preserves_settlement() -> Steps:
    """Trying to add a nonmember leaves the rent agreement, expense, and Jo's payment intact."""
    yield expect(
        group.has_edit_count(3),
        september_expense.has_shares({maya: dollars(600), jo: dollars(400)}),
        rent_payment.has_amount(dollars(400)),
        jo.is_settled(),
    )

    rejected = (
        september_rent_terms.correct_to(weights=equal_shares(maya, guest))
        .recorded_by(maya, at=instant("2026-11-03 18:15Z"))
        .expect_rejection(because="Every split participant must belong to the circle.")
    )
    yield rejected.focus_on(jo)

    yield expect(
        group.has_edit_count(3),
        september_expense.has_shares({maya: dollars(600), jo: dollars(400)}),
        jo.is_settled(),
        maya.is_settled(),
        group.suggests(),
    )
