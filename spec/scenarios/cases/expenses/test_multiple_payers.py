from scenarios.casebook import (
    Steps,
    circle,
    dollars,
    equal_shares,
    expect,
    expense,
    group,
    member,
    scenario,
)
from scenarios.fixtures.maya_and_jo import jo, maya

leo = member("Leo", id=3)


@scenario(
    id="expenses.correct_shared_parking_charge", start=circle("Parking", members=(jo, maya, leo))
)
def case_correct_shared_parking_charge() -> Steps:
    """Jo and Maya pay for parking. Correcting the charge keeps Maya and Leo's equal split."""
    parking = expense("parking")
    original = parking.charge(
        dollars(80),
        on="2026-09-12",
        paid_by={jo: dollars(60), maya: dollars(20)},
        split=equal_shares(maya, leo),
    ).recorded_by(jo, at="2026-09-12T18:00:00Z")
    yield original

    yield expect(parking).has_shares({maya: dollars(40), leo: dollars(40)})
    yield expect(jo).can_collect(dollars(60))
    yield expect(maya).owes(dollars(20))
    yield expect(leo).owes(dollars(40))

    incomplete = parking.correct_charge(dollars(90)).recorded_by(maya, at="2026-09-13T10:00:00Z")
    yield expect(group).rejects(
        incomplete,
        because="Payer amounts total 8000 cents. The bill charge is 9000 cents.",
    )
    yield expect(group).has_history(original)
    yield expect(parking).has_shares({maya: dollars(40), leo: dollars(40)})

    correction = parking.correct_charge(
        dollars(90), paid_by={jo: dollars(70), maya: dollars(20)}
    ).recorded_by(maya, at="2026-09-13T10:05:00Z")
    yield correction

    yield expect(parking).has_shares({maya: dollars(45), leo: dollars(45)})
    yield expect(jo).can_collect(dollars(70))
    yield expect(maya).owes(dollars(25))
    yield expect(leo).owes(dollars(45))
    yield expect(group).has_history(original, correction)
