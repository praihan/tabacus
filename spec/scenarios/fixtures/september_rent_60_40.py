"""Maya covers September's $1,000 rent. Maya's share is 60% and Jo's is 40%."""

from casebook import Fixture, circle, day, dollars, expense, instant, named_split, payment
from scenarios.fixtures.maya_and_jo import jo, maya

rent = named_split("rent")
september_rent_terms = rent.definition("rent-september")

september_rent_agreed = Fixture(
    id="rent.september_agreed",
    title="From September 1, Maya covers 60% of rent and Jo covers 40%.",
    start=circle("Home", members=(maya, jo)),
    steps=(
        september_rent_terms.starts_on(day("2026-09-01"), weights={maya: 3, jo: 2}).recorded_by(
            maya, at=instant("2026-09-01 16:00Z")
        ),
    ),
)

september_expense = expense("september-rent")
september_rent_due = Fixture(
    id="rent.september_due",
    title="Maya paid September rent and Jo owes her $400",
    start=september_rent_agreed,
    steps=(
        maya.pays_for(
            september_expense.id, dollars(1_000), on=day("2026-09-28"), split=rent
        ).recorded_by(maya, at=instant("2026-09-28 18:00Z")),
    ),
)

rent_payment = payment("jo-paid-september-rent")
jo_pays_rent = jo.pays(maya, dollars(400), on=day("2026-09-29"), id=rent_payment.id)

settled_september_rent = Fixture(
    id="rent.september_settled",
    title="Jo paid her $400 share and recorded it on October 1",
    start=september_rent_due,
    steps=(jo_pays_rent.recorded_by(jo, at=instant("2026-10-01 17:00Z")),),
)
