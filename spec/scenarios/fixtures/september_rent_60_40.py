"""Maya covers September's $1,000 rent. Maya's share is 60% and Jo's is 40%."""

from scenarios.casebook import Fixture, circle, dollars, expense, named_split, payment
from scenarios.fixtures.maya_and_jo import jo, maya

rent = named_split("rent")
september_rent_terms = rent.definition("rent-september")

september_rent_agreed = Fixture(
    id="rent.september_agreed",
    title="Maya and Jo share rent three shares to two from September 1",
    start=circle("Home", members=(maya, jo)),
    steps=(
        september_rent_terms.starts_on("2026-09-01", shares={maya: 3, jo: 2}).recorded_by(
            maya, at="2026-09-01T16:00:00Z"
        ),
    ),
)

september_expense = expense("september-rent")
september_rent_due = Fixture(
    id="rent.september_due",
    title="Maya paid September rent and Jo owes her $400",
    start=september_rent_agreed,
    steps=(
        maya.covers_bill(
            september_expense.id, dollars(1_000), on="2026-09-28", split=rent
        ).recorded_by(maya, at="2026-09-28T18:00:00Z"),
    ),
)

rent_payment = payment("jo-paid-september-rent")
jo_pays_rent = jo.pays(maya, dollars(400), on="2026-09-29", id=rent_payment.id)

settled_september_rent = Fixture(
    id="rent.september_settled",
    title="Jo paid her $400 share and recorded it on October 1",
    start=september_rent_due,
    steps=(jo_pays_rent.recorded_by(jo, at="2026-10-01T17:00:00Z"),),
)
