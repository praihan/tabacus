"""Maya and Jo share electricity at Home and paint at the Studio."""

from casebook import (
    Fixture,
    circle,
    day,
    dollars,
    equal_weights,
    instant,
    member,
    named_split,
    payment,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)

home = circle("Home", members=(maya, jo))
utilities = named_split("utilities")
home_utilities_due = Fixture(
    id="home.utilities_due",
    title="Maya paid $80 for electricity and Jo owes her $40",
    start=home,
    steps=(
        utilities.definition("september")
        .starts_on(day("2026-09-01"), weights=equal_weights(maya, jo))
        .recorded_by(maya, at=instant("2026-09-01 09:00Z")),
        maya.pays_for(
            "electricity", dollars(80), on=day("2026-09-10"), split=utilities
        ).recorded_by(maya, at=instant("2026-09-10 18:00Z")),
    ),
)

utilities_payment = payment("utilities")
pay_utilities = jo.pays(
    maya, dollars(40), on=day("2026-09-12"), id=utilities_payment.id
).recorded_by(jo, at=instant("2026-09-12 12:00Z"))
home_utilities_settled = Fixture(
    id="home.utilities_settled",
    title="Jo pays Maya her $40 share of electricity",
    start=home_utilities_due,
    steps=(pay_utilities,),
)

studio = circle("Studio", members=(maya, jo))
supplies = named_split("supplies")
studio_supplies_due = Fixture(
    id="studio.supplies_due",
    title="Jo paid $80 for paint and Maya owes her $40",
    start=studio,
    steps=(
        supplies.definition("september")
        .starts_on(day("2026-09-01"), weights=equal_weights(maya, jo))
        .recorded_by(jo, at=instant("2026-09-01 10:00Z")),
        jo.pays_for("paint", dollars(80), on=day("2026-09-11"), split=supplies).recorded_by(
            jo, at=instant("2026-09-11 18:00Z")
        ),
    ),
)
