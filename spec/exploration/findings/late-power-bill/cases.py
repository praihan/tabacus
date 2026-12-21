"""A late utility bill must use the corrected agreement in force on its own date.

Related design

- [Expense dates](../../../design/splits.md#dates)
- [Changing an agreement](../../../design/splits.md#changes)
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

maya, jo = member("Maya", id=1), member("Jo", id=2)
home = circle("Home", members=(maya, jo))
utilities = named_split("utilities")
october, november = utilities.definition("away"), utilities.definition("both")
gas, power = expense("gas"), expense("power")
corrected = expect(
    gas.uses_definition(october),
    gas.has_shares({maya: dollars(60), jo: dollars(20)}),
    maya.owes(dollars(60)),
    jo.can_collect(dollars(60)),
    group.suggests(transfer(maya, jo, dollars(60))),
)
received = instant("2026-11-02 12:00Z")


def before_power() -> Steps:
    """Jo spent most of October away and agreed to cover a quarter that month."""
    halves = equal_shares(maya, jo)
    yield october.starts_on(day("2026-10-01"), weights=halves).recorded_by(
        maya, at=instant("2026-10-01 09:00Z")
    )
    yield jo.pays_for(gas.id, dollars(80), on=day("2026-10-16"), split=utilities).recorded_by(
        jo, at=instant("2026-10-16 12:00Z")
    )
    yield expect(
        gas.has_shares({maya: dollars(40), jo: dollars(40)}),
        group.suggests(transfer(maya, jo, dollars(40))),
    )
    yield october.correct_to({maya: 3, jo: 1}).recorded_by(jo, at=instant("2026-10-17 09:00Z"))
    yield corrected
    yield november.starts_on(day("2026-11-01"), weights=halves).recorded_by(
        maya, at=instant("2026-11-01 09:00Z")
    )
    yield corrected


@scenario(id="utilities.last_day_away", start=home)
def case_last_day_away() -> Steps:
    """The October 31 bill uses the corrected quarter. Maya owes Jo $10."""
    yield from before_power()
    yield (
        maya.pays_for(power.id, dollars(200), on=day("2026-10-31"), split=utilities)
        .recorded_by(maya, at=received)
        .focus_on(jo)
    )
    yield expect(
        gas.has_shares({maya: dollars(60), jo: dollars(20)}),
        power.uses_definition(october),
        power.has_shares({maya: dollars(150), jo: dollars(50)}),
        jo.can_collect(dollars(10)),
        maya.owes(dollars(10)),
        group.suggests(transfer(maya, jo, dollars(10))),
    )


@scenario(id="utilities.first_day_back", start=home)
def case_first_day_back() -> Steps:
    """The November 1 bill uses the new halves. Jo owes Maya $40."""
    yield from before_power()
    yield (
        maya.pays_for(power.id, dollars(200), on=day("2026-11-01"), split=utilities)
        .recorded_by(maya, at=received)
        .focus_on(jo)
    )
    yield expect(
        gas.has_shares({maya: dollars(60), jo: dollars(20)}),
        power.uses_definition(november),
        power.has_shares({maya: dollars(100), jo: dollars(100)}),
        jo.owes(dollars(40)),
        maya.can_collect(dollars(40)),
        group.suggests(transfer(jo, maya, dollars(40))),
    )
