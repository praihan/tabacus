from casebook import (
    Steps,
    dollars,
    equal_shares,
    expect,
    expense,
    group,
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


@scenario(id="splits.correct_settled_rent", start=settled_september_rent)
def case_correct_settled_rent() -> Steps:
    """Correcting September rent to equal shares leaves Jo owing $100."""
    yield expect(jo).is_settled()
    yield expect(maya).is_settled()
    yield expect(group).suggests()
    yield expect(september_expense).has_shares({maya: dollars(600), jo: dollars(400)})
    yield expect(rent_payment).was_paid_on("2026-09-29")
    yield expect(rent_payment).was_recorded_by(jo, at="2026-10-01T17:00:00Z")

    yield september_rent_terms.correct_to(weights=equal_shares(maya, jo)).recorded_by(
        maya, at="2026-11-03T18:15:00Z"
    )

    yield expect(jo).owes(dollars(100))
    yield expect(maya).can_collect(dollars(100))
    yield expect(rent_payment).has_amount(dollars(400))
    yield expect(september_expense).has_shares({maya: dollars(500), jo: dollars(500)})
    yield expect(group).suggests(transfer(jo, maya, dollars(100)))


october_expense = expense("october-rent")
october_terms = rent.definition("rent-october")


@scenario(id="splits.correction_stops_at_next_definition", start=settled_september_rent)
def case_correction_stops_at_next_definition() -> Steps:
    """Correcting September rent leaves October's agreement in effect"""
    yield expect(september_expense).has_shares({maya: dollars(600), jo: dollars(400)})
    yield expect(rent_payment).has_amount(dollars(400))
    yield expect(jo).is_settled()

    yield october_terms.starts_on("2026-10-01", weights={maya: 1, jo: 3}).recorded_by(
        jo, at="2026-10-01T18:00:00Z"
    )
    yield maya.pays_for(
        october_expense.id, dollars(1_000), on="2026-10-01", split=rent
    ).recorded_by(maya, at="2026-10-01T19:00:00Z")

    yield expect(october_expense).has_shares({maya: dollars(250), jo: dollars(750)})
    yield expect(jo).owes(dollars(750))

    yield september_rent_terms.correct_to(weights=equal_shares(maya, jo)).recorded_by(
        maya, at="2026-11-03T18:15:00Z"
    )

    yield expect(october_expense).uses_definition(october_terms)
    yield expect(october_expense).has_shares({maya: dollars(250), jo: dollars(750)})
    yield expect(september_expense).has_shares({maya: dollars(500), jo: dollars(500)})
    yield expect(jo).owes(dollars(850))


guest = member("Guest", id=99)


@scenario(id="splits.rejected_edit_preserves_settlement", start=settled_september_rent)
def case_rejected_edit_preserves_settlement() -> Steps:
    """A rejected outsider edit preserves the rent agreement, bill, and Jo's payment."""
    yield expect(group).has_edit_count(3)
    yield expect(september_expense).has_shares({maya: dollars(600), jo: dollars(400)})
    yield expect(rent_payment).has_amount(dollars(400))
    yield expect(jo).is_settled()

    yield expect(group).rejects(
        september_rent_terms.correct_to(weights=equal_shares(maya, guest)).recorded_by(
            maya, at="2026-11-03T18:15:00Z"
        ),
        because="Every split participant must belong to the circle.",
    )

    yield expect(group).has_edit_count(3)
    yield expect(september_expense).has_shares({maya: dollars(600), jo: dollars(400)})
    yield expect(jo).is_settled()
    yield expect(maya).is_settled()
    yield expect(group).suggests()
