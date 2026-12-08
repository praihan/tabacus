"""A payer's contribution and their share of an expense determine their balance."""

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
    transfer,
)
from scenarios.fixtures.maya_and_jo import jo, maya

leo = member("Leo", id=3)


@scenario(id="expenses.paying_just_your_share", start=circle("Dinner", members=(maya, jo, leo)))
def case_jo_paid_her_share() -> Steps:
    """Jo paid exactly her $30 share. Only Leo owes Maya."""
    dinner = expense("dinner")
    yield dinner.charge(
        dollars(90),
        on=day("2026-11-07"),
        paid_by={maya: dollars(60), jo: dollars(30)},
        split=equal_shares(maya, jo, leo),
    ).recorded_by(leo, at=instant("2026-11-07 12:00Z"))

    yield expect(dinner).has_shares({maya: dollars(30), jo: dollars(30), leo: dollars(30)})
    yield expect(jo).is_settled()
    yield expect(maya).can_collect(dollars(30))
    yield expect(leo).owes(dollars(30))
    yield expect(group).suggests(transfer(leo, maya, dollars(30)))
