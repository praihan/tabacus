"""A sole payer covers the revised charge automatically.

When several people paid the merchant, their amounts must add up to the new charge.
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
    scenario,
)
from scenarios.fixtures.maya_and_jo import jo, maya

leo = member("Leo", id=3)


@scenario(
    id="expenses.charge_corrections.sole_payer_covers_increase",
    start=circle("Home", members=(maya, jo)),
)
def case_sole_payer_covers_increase() -> Steps:
    """A sole payer automatically covers a charge increase."""
    lunch = expense("lunch")
    yield maya.pays_for(
        lunch.id, dollars(10), on=day("2026-09-12"), split=equal_shares(maya, jo)
    ).recorded_by(maya, at=instant("2026-09-12 12:00Z"))
    yield expect(jo).owes(dollars(5))

    yield lunch.correct_charge(dollars(20)).recorded_by(jo, at=instant("2026-09-13 09:00Z"))
    yield expect(lunch).has_shares({maya: dollars(10), jo: dollars(10)})
    yield expect(maya).can_collect(dollars(10))
    yield expect(jo).owes(dollars(10))


@scenario(
    id="expenses.charge_corrections.multiple_payers_must_cover_increase",
    start=circle("Parking", members=(jo, maya, leo)),
)
def case_multiple_payers_must_cover_increase() -> Steps:
    """When several people pay for an expense, their amounts must add up to the revised charge.

    Jo paid $60 and Maya paid $20. Changing only the charge to $90 is rejected.
    Changing Jo's amount to $70 in the same edit succeeds.
    """
    parking = expense("parking")
    original = parking.charge(
        dollars(80),
        on=day("2026-09-12"),
        paid_by={jo: dollars(60), maya: dollars(20)},
        split=equal_shares(maya, leo),
    ).recorded_by(jo, at=instant("2026-09-12 18:00Z"))
    yield original

    yield expect(parking).has_shares({maya: dollars(40), leo: dollars(40)})

    incomplete = parking.correct_charge(dollars(90)).recorded_by(
        maya, at=instant("2026-09-13 10:00Z")
    )
    yield expect(group).rejects(
        incomplete,
        because="Payer amounts total 8000 cents. The expense charge is 9000 cents.",
    )
    yield expect(group).has_history(original)
    yield expect(parking).has_contributions({jo: dollars(60), maya: dollars(20)})
    yield expect(parking).has_shares({maya: dollars(40), leo: dollars(40)})

    correction = parking.correct_charge(
        dollars(90), paid_by={jo: dollars(70), maya: dollars(20)}
    ).recorded_by(maya, at=instant("2026-09-13 10:05Z"))
    yield correction

    yield expect(parking).has_contributions({jo: dollars(70), maya: dollars(20)})
    yield expect(parking).has_shares({maya: dollars(45), leo: dollars(45)})
    yield expect(jo).can_collect(dollars(70))
    yield expect(maya).owes(dollars(25))
    yield expect(leo).owes(dollars(45))
    yield expect(group).has_history(original, correction)
