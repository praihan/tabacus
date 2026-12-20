"""An expense can cost zero cents. A negative charge is rejected before it enters history.

Related design

- [Recording expenses](../../design/expenses.md#recording)
"""

from casebook import (
    Steps,
    cents,
    circle,
    day,
    dollars,
    expect,
    expense,
    group,
    instant,
    named_split,
    scenario,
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
        .expect_rejection(because="An expense amount must be a nonnegative number of whole cents.")
    )

    yield expect(group.has_history(agreement))
