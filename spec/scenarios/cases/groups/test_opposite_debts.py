from scenarios.casebook import (
    Steps,
    cents,
    circle,
    dollars,
    equal_shares,
    expect,
    group,
    in_group,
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
        .starts_on("2026-09-01", shares=equal_shares(maya, jo))
        .recorded_by(maya, at="2026-09-01T09:00:00Z")
    )
    yield home(
        maya.covers_bill("electricity", dollars(80), on="2026-09-10", split=utilities).recorded_by(
            maya, at="2026-09-10T18:00:00Z"
        )
    )
    yield home(expect(jo).owes(dollars(40)))

    supplies = named_split("supplies")
    yield studio(
        supplies.definition("september")
        .starts_on("2026-09-01", shares=equal_shares(maya, jo))
        .recorded_by(jo, at="2026-09-01T10:00:00Z")
    )
    yield studio(
        jo.covers_bill("paint", dollars(80), on="2026-09-11", split=supplies).recorded_by(
            jo, at="2026-09-11T18:00:00Z"
        )
    )
    yield studio(expect(maya).owes(dollars(40)))

    yield home(
        jo.pays(maya, dollars(40), on="2026-09-12", id="utilities-payment").recorded_by(
            jo, at="2026-09-12T12:00:00Z"
        )
    )
    yield home(expect(group).has_balances({jo: cents(0), maya: cents(0)}))
    yield studio(expect(maya).owes(dollars(40)))

    yield studio(
        maya.pays(jo, dollars(10), on="2026-09-13", id="supplies-payment").recorded_by(
            maya, at="2026-09-13T12:00:00Z"
        )
    )
    yield studio(expect(maya).owes(dollars(30)))
    yield studio(expect(jo).can_collect(dollars(30)))
    yield home(expect(group).has_balances({jo: cents(0), maya: cents(0)}))
