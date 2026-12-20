"""The same people can share expenses in two Circles. Each Circle keeps its own entries and balances.

Related design

- [Independent group balances](../../design/groups.md#membership)
"""

from casebook import (
    GroupedSteps,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    expense,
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
def case_opposite_debts_settle_separately() -> GroupedSteps:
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
    yield home(expect(jo.owes(dollars(40))))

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
    yield studio(expect(maya.owes(dollars(40))))

    yield home(
        jo.pays(maya, dollars(40), on=day("2026-09-12"), id="utilities-payment").recorded_by(
            jo, at=instant("2026-09-12 12:00Z")
        )
    )
    yield home(expect(group.everyone_is_settled()))
    yield studio(expect(maya.owes(dollars(40))))

    yield studio(
        maya.pays(jo, dollars(10), on=day("2026-09-13"), id="supplies-payment").recorded_by(
            maya, at=instant("2026-09-13 12:00Z")
        )
    )
    yield studio(
        expect(
            maya.owes(dollars(30)),
            jo.can_collect(dollars(30)),
        )
    )
    yield home(expect(group.everyone_is_settled()))


@scenario(
    id="groups.same_expense_id_in_two_circles",
    start={
        "home": circle("Home", members=(maya, jo)),
        "studio": circle("Studio", members=(maya, jo)),
    },
)
def case_two_receipts_named_paint() -> GroupedSteps:
    """Correcting Home's paint receipt leaves Studio's receipt with the same ID intact."""
    home, studio = in_group("home"), in_group("studio")
    paint = expense("paint")
    saturday = day("2026-11-07")
    noon = instant("2026-11-07 12:00Z")
    yield home(
        maya.pays_for(paint.id, dollars(20), on=saturday, split={jo: 1}).recorded_by(maya, at=noon)
    )
    yield studio(
        jo.pays_for(paint.id, dollars(50), on=saturday, split={maya: 1}).recorded_by(jo, at=noon)
    )

    yield home(paint.correct_charge(dollars(12)).recorded_by(jo, at=instant("2026-11-07 18:00Z")))
    yield home(
        expect(
            paint.has_shares({jo: dollars(12)}),
            jo.owes(dollars(12)),
        )
    )
    yield studio(
        expect(
            paint.has_shares({maya: dollars(50)}),
            maya.owes(dollars(50)),
        )
    )
