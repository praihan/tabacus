"""Correcting a dated split recalculates shares only for expenses that use that definition.

Recorded payments keep their amounts, even when a correction reopens a settled balance.

Related design

- [Changing a named split](../../design/splits.md#changes)
- [Reopening settled balances](../../design/balances.md#corrections)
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
    named_split,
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


lee = member("Lee", id=3)


@scenario(id="splits.omitted_housemate", start=circle("Home", members=(maya, jo, lee)))
def case_omitted_housemate() -> Steps:
    """Including Lee on both utilities turns Maya's $30 debt into a $10 credit.

    Lee has always been in Home. The roommates left him off the
    agreement used for both Maya's and Jo's bills.
    """
    utilities = named_split("utilities")
    terms = utilities.definition("initial")
    yield terms.starts_on(day("2026-10-01"), weights=equal_shares(maya, jo)).recorded_by(
        maya, at=instant("2026-10-01 12:00Z")
    )
    power, internet = expense("power"), expense("internet")
    yield maya.pays_for(power.id, dollars(90), on=day("2026-10-03"), split=utilities).recorded_by(
        maya, at=instant("2026-10-03 12:00Z")
    )
    yield jo.pays_for(internet.id, dollars(150), on=day("2026-10-09"), split=utilities).recorded_by(
        jo, at=instant("2026-10-09 12:00Z")
    )
    unchanged = (
        power.uses_definition(terms),
        internet.uses_definition(terms),
        power.has_contributions({maya: dollars(90)}),
        internet.has_contributions({jo: dollars(150)}),
    )
    yield expect(
        *unchanged,
        power.has_shares({maya: dollars(45), jo: dollars(45)}),
        internet.has_shares({maya: dollars(75), jo: dollars(75)}),
        maya.owes(dollars(30)),
        jo.can_collect(dollars(30)),
        lee.is_settled(),
        group.suggests(transfer(maya, jo, dollars(30))),
    )

    yield (
        terms.correct_to(weights=equal_shares(maya, jo, lee))
        .recorded_by(lee, at=instant("2026-10-10 12:00Z"))
        .focus_on(maya)
    )
    yield expect(
        *unchanged,
        power.has_shares({maya: dollars(30), jo: dollars(30), lee: dollars(30)}),
        internet.has_shares({maya: dollars(50), jo: dollars(50), lee: dollars(50)}),
        maya.can_collect(dollars(10)),
        jo.can_collect(dollars(70)),
        lee.owes(dollars(80)),
        group.suggests(transfer(lee, maya, dollars(10)), transfer(lee, jo, dollars(70))),
    )


@scenario(id="splits.replace_one_rider", start=circle("Home", members=(maya, jo, lee)))
def case_replace_one_rider() -> Steps:
    """Replacing Jo with Lee on the locker bill leaves Lee owing Jo $60.

    Maya and Lee use the lockers. Jo pays her suggested $60 before
    noticing that the agreement lists her in Lee's place.
    """
    october = day("2026-10-01")
    lockers = named_split("lockers")
    terms = lockers.definition("autumn")
    bill = expense("bike-lockers")
    original = terms.starts_on(october, weights=equal_shares(maya, jo)).recorded_by(
        maya, at=instant("2026-10-01 09:00Z")
    )
    yield original
    charge = maya.pays_for(bill.id, dollars(120), on=october, split=lockers).recorded_by(
        maya, at=instant("2026-10-01 09:10Z")
    )
    yield charge
    yield expect(
        bill.has_shares({maya: dollars(60), jo: dollars(60)}),
        group.suggests(transfer(jo, maya, dollars(60))),
    )
    sent = jo.pays(maya, dollars(60), on=october, id="my-half").recorded_by(
        jo, at=instant("2026-10-01 17:00Z")
    )
    yield sent
    yield expect(group.everyone_is_settled(), group.suggests())

    yield (
        terms.correct_to({maya: 1, lee: 0})
        .recorded_by(jo, at=instant("2026-10-02 08:59Z"))
        .expect_rejection(because="A share weight must be a positive whole number.")
    )
    yield expect(
        group.has_history(original, charge, sent),
        bill.has_shares({maya: dollars(60), jo: dollars(60)}),
        group.everyone_is_settled(),
        group.suggests(),
    )

    correction = terms.correct_to(equal_shares(maya, lee)).recorded_by(
        jo, at=instant("2026-10-02 09:00Z")
    )
    yield correction.focus_on(jo)
    yield expect(
        group.has_history(original, charge, sent, correction),
        bill.uses_definition(terms),
        bill.has_contributions({maya: dollars(120)}),
        bill.has_shares({maya: dollars(60), lee: dollars(60)}),
        group.has_payment_total(dollars(60), sender=jo, recipient=maya),
        maya.is_settled(),
        jo.can_collect(dollars(60)),
        lee.owes(dollars(60)),
        group.suggests(transfer(lee, jo, dollars(60))),
    )
