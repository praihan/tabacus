"""An expense can cost zero cents. A negative charge is rejected before it enters history.

Related design

- [Recording expenses](../../design/expenses.md#recording)
- [Correcting a charge](../../design/expenses.md#corrections)
- [Reopening a settled balance](../../design/balances.md#corrections)
"""

from casebook import (
    Steps,
    cents,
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
    payment,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya

free_expense = expense("free-rent")


@scenario(id="expenses.zero_cost", start=circle("Home", members=(maya, jo)))
def case_zero_cost() -> Steps:
    """A zero-cost expense gives each participant a zero share."""
    rent = named_split("rent")
    yield (
        rent.definition("rent-september")
        .starts_on(day("2026-09-01"), weights={maya: 3, jo: 2})
        .recorded_by(maya, at=instant("2026-09-01 16:00Z"))
    )

    yield maya.pays_for(free_expense.id, cents(0), on=day("2026-09-01"), split=rent).recorded_by(
        maya, at=instant("2026-09-01 18:00Z")
    )

    yield expect(
        free_expense.has_shares({maya: cents(0), jo: cents(0)}),
        group.everyone_is_settled(),
        group.suggests(),
    )


rae, sol = member("Rae", id=1), member("Sol", id=2)


@scenario(id="expenses.volunteer_rate", start=circle("Volunteers", members=(rae, sol)))
def case_volunteer_rate() -> Steps:
    """Correcting the class fee to $0 leaves Rae owing Sol the full $90.

    Rae enters the public price for two places. Sol pays half before
    they check the receipt and see the class was free for volunteers.
    """
    friday = day("2026-09-11")
    course = expense("class")
    listed = rae.pays_for(
        course.id, dollars(180), on=friday, split=equal_shares(rae, sol)
    ).recorded_by(rae, at=instant("2026-09-11 12:00Z"))
    yield listed
    half = sol.pays(rae, dollars(90), on=friday, id="half").recorded_by(
        sol, at=instant("2026-09-11 12:15Z")
    )
    yield half
    yield expect(
        course.has_contributions({rae: dollars(180)}),
        course.has_shares({rae: dollars(90), sol: dollars(90)}),
        group.everyone_is_settled(),
        group.suggests(),
    )

    actual = course.correct(dollars(0)).recorded_by(rae, at=instant("2026-09-11 12:30Z"))
    yield actual.focus_on(sol)
    yield expect(
        group.has_history(listed, half, actual),
        course.has_contributions({rae: dollars(0)}),
        course.has_shares({rae: dollars(0), sol: dollars(0)}),
        payment("half").has_amount(dollars(90)),
        group.has_payment_count(1),
        group.has_payment_total(dollars(90), sender=sol, recipient=rae),
        sol.can_collect(dollars(90)),
        rae.owes(dollars(90)),
        group.suggests(suggested_payment(rae, sol, dollars(90))),
    )


@scenario(
    id="expenses.negative_charge_rejected",
    start=circle("Home", members=(maya, jo)),
)
def case_negative_charge() -> Steps:
    """A negative merchant charge is rejected and the rent agreement stays in history."""
    rent_split = named_split("rent")
    agreement = (
        rent_split.definition("rent-september")
        .starts_on(day("2026-09-01"), weights={maya: 3, jo: 2})
        .recorded_by(maya, at=instant("2026-09-01 16:00Z"))
    )
    yield agreement

    yield (
        maya.pays_for("negative", dollars(-1), on=day("2026-09-01"), split=rent_split)
        .recorded_by(maya, at=instant("2026-09-01 18:00Z"))
        .expect_rejection(
            because="A final cost or exact share must be a nonnegative number of whole cents."
        )
    )

    yield expect(group.has_history(agreement))
