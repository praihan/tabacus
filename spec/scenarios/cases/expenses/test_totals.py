from scenarios.casebook import (
    Steps,
    cents,
    circle,
    dollars,
    expect,
    expense,
    group,
    named_split,
    scenario,
)
from scenarios.fixtures.maya_and_jo import jo, maya

free_expense = expense("free-rent")


@scenario(id="expenses.zero_cost", start=circle("Home", members=(maya, jo)))
def case_zero_cost() -> Steps:
    """A zero-cost bill gives each participant a zero share"""
    rent = named_split("rent")
    yield (
        rent.definition("rent-september")
        .starts_on("2026-09-01", shares={maya: 3, jo: 2})
        .recorded_by(maya, at="2026-09-01T16:00:00Z")
    )

    yield maya.covers_bill(free_expense.id, cents(0), on="2026-09-01", split=rent).recorded_by(
        maya, at="2026-09-01T18:00:00Z"
    )

    yield expect(free_expense).has_shares({maya: cents(0), jo: cents(0)})
    yield expect(group).has_balances({maya: cents(0), jo: cents(0)})
    yield expect(group).suggests()


@scenario(
    id="expenses.negative_charge_rejected",
    start=circle("Home", members=(maya, jo)),
)
def case_negative_charge() -> Steps:
    """A negative merchant charge is rejected and the rent agreement stays in history."""
    rent_split = named_split("rent")
    agreement = (
        rent_split.definition("rent-september")
        .starts_on("2026-09-01", shares={maya: 3, jo: 2})
        .recorded_by(maya, at="2026-09-01T16:00:00Z")
    )
    yield agreement

    yield expect(group).rejects(
        lambda: maya.covers_bill(
            "negative", dollars(-1), on="2026-09-01", split=rent_split
        ).recorded_by(maya, at="2026-09-01T18:00:00Z"),
        because="A bill total must be a nonnegative number of whole cents.",
    )

    yield expect(group).has_history(agreement)
