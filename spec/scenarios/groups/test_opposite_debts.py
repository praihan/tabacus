"""Opposite debts in two Circles stay separate as members pay down each balance."""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    group,
    in_group,
    instant,
    named_split,
    scenario,
)
from scenarios.fixtures.maya_and_jo import jo, maya


@scenario(
    id="groups.opposite_debts_settle_separately",
    start={
        "home": circle("Home", members=(maya, jo)),
        "studio": circle("Studio", members=(maya, jo)),
    },
)
def case_opposite_debts_settle_separately() -> Steps:
    """Jo settles Home, and Maya's later payment in Studio leaves Home settled."""
    home = in_group("home")
    studio = in_group("studio")

    utilities = named_split("utilities")
    yield home(
        utilities.definition("september")
        .starts_on(day("2026-09-01"), weights=equal_shares(maya, jo))
        .recorded_by(maya, at=instant("2026-09-01 09:00Z"))
    )
    yield home(
        maya.pays_for(
            "electricity", dollars(80), on=day("2026-09-10"), split=utilities
        ).recorded_by(maya, at=instant("2026-09-10 18:00Z"))
    )
    yield home(expect(jo).owes(dollars(40)))

    supplies = named_split("supplies")
    yield studio(
        supplies.definition("september")
        .starts_on(day("2026-09-01"), weights=equal_shares(maya, jo))
        .recorded_by(jo, at=instant("2026-09-01 10:00Z"))
    )
    yield studio(
        jo.pays_for("paint", dollars(80), on=day("2026-09-11"), split=supplies).recorded_by(
            jo, at=instant("2026-09-11 18:00Z")
        )
    )
    yield studio(expect(maya).owes(dollars(40)))

    yield home(
        jo.pays(maya, dollars(40), on=day("2026-09-12"), id="utilities-payment").recorded_by(
            jo, at=instant("2026-09-12 12:00Z")
        )
    )
    yield home(expect(group).everyone_is_settled())
    yield studio(expect(maya).owes(dollars(40)))

    yield studio(
        maya.pays(jo, dollars(10), on=day("2026-09-13"), id="supplies-payment").recorded_by(
            maya, at=instant("2026-09-13 12:00Z")
        )
    )
    yield studio(expect(maya).owes(dollars(30)))
    yield studio(expect(jo).can_collect(dollars(30)))
    yield home(expect(group).everyone_is_settled())
