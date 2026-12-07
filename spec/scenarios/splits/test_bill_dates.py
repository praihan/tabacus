"""An expense with a named split uses the definition in effect on its date.

If no definition applies, the error identifies the expense, the split, and the expense date.
"""

from casebook import (
    Steps,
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
    scenario,
)
from scenarios.fixtures.maya_and_jo import jo, maya

ana, ben = member("Ana", id=1), member("Ben", id=2)
studio = circle("Studio", members=(ana, ben))
studio_costs = named_split("studio-costs")
may_terms, june_terms = studio_costs.definition("may"), studio_costs.definition("june")
may_expense, june_expense = expense("may-visit"), expense("june-visit")


@scenario(id="splits.backdated_bill_uses_effective_terms", start=studio)
def case_backdated_bill() -> Steps:
    """A May expense entered after a June expense still uses May's agreement."""
    yield may_terms.starts_on(day("2026-05-01"), weights={ana: 2, ben: 1}).recorded_by(
        ana, at=instant("2026-05-01 14:00Z")
    )
    yield june_terms.starts_on(day("2026-06-01"), weights=equal_shares(ana, ben)).recorded_by(
        ben, at=instant("2026-06-01 14:00Z")
    )
    yield ana.pays_for(
        june_expense.id, dollars(90), on=day("2026-06-01"), split=studio_costs
    ).recorded_by(ana, at=instant("2026-06-01 17:00Z"))
    yield ana.pays_for(
        may_expense.id, dollars(90), on=day("2026-05-31"), split=studio_costs
    ).recorded_by(ana, at=instant("2026-06-02 17:00Z"))

    yield expect(may_expense).uses_definition(may_terms)
    yield expect(may_expense).has_shares({ana: dollars(60), ben: dollars(30)})
    yield expect(june_expense).uses_definition(june_terms)
    yield expect(june_expense).has_shares({ana: dollars(45), ben: dollars(45)})


@scenario(
    id="splits.rejection_identifies_each_backdated_bill",
    start=circle("Home", members=(maya, jo)),
)
def case_no_definition_on_bill_date() -> Steps:
    """When rent terms start September 1, the error identifies each August 31 expense by ID."""
    rent = named_split("rent")
    yield (
        rent.definition("rent-september")
        .starts_on(day("2026-09-01"), weights={maya: 3, jo: 2})
        .recorded_by(maya, at=instant("2026-09-01 16:00Z"))
    )

    yield expect(group).rejects(
        maya.pays_for("cabin-32", dollars(100), on=day("2026-08-31"), split=rent).recorded_by(
            maya, at=instant("2026-09-02 17:00Z")
        ),
        because="Expense 'cabin-32' uses split 'rent', which has no definition on or before 2026-08-31.",
    )
    yield expect(group).rejects(
        maya.pays_for("cabin-33", dollars(100), on=day("2026-08-31"), split=rent).recorded_by(
            maya, at=instant("2026-09-02 17:01Z")
        ),
        because="Expense 'cabin-33' uses split 'rent', which has no definition on or before 2026-08-31.",
    )

    yield expect(group).has_edit_count(1)
