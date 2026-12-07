from scenarios.casebook import (
    Steps,
    cents,
    circle,
    dollars,
    equal_shares,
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

    yield maya.pays_for(free_expense.id, cents(0), on="2026-09-01", split=rent).recorded_by(
        maya, at="2026-09-01T18:00:00Z"
    )

    yield expect(free_expense).has_shares({maya: cents(0), jo: cents(0)})
    yield expect(group).everyone_is_settled()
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
        maya.pays_for("negative", dollars(-1), on="2026-09-01", split=rent_split).recorded_by(
            maya, at="2026-09-01T18:00:00Z"
        ),
        because="A bill total must be a nonnegative number of whole cents.",
    )

    yield expect(group).has_history(agreement)


@scenario(
    id="expenses.sole_payer_covers_corrected_charge", start=circle("Home", members=(maya, jo))
)
def case_sole_payer_covers_corrected_charge() -> Steps:
    """Maya still covers the full bill when Jo corrects it from $10 to $20."""
    lunch = expense("lunch")
    yield maya.pays_for(
        lunch.id, dollars(10), on="2026-09-12", split=equal_shares(maya, jo)
    ).recorded_by(maya, at="2026-09-12T12:00:00Z")
    yield expect(jo).owes(dollars(5))

    yield lunch.correct_charge(dollars(20)).recorded_by(jo, at="2026-09-13T09:00:00Z")
    yield expect(lunch).has_shares({maya: dollars(10), jo: dollars(10)})
    yield expect(maya).can_collect(dollars(10))
    yield expect(jo).owes(dollars(10))
