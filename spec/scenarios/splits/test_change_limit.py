"""A named split may cover more expenses than members can revise in one change.

Related design

- [Recalculation limit](../../design/splits.md#recalculation-limit)
- [Rounding](../../design/splits.md#rounding)
- [Correcting an expense](../../design/expenses.md#corrections)
"""

from datetime import date, timedelta

from casebook import (
    CalendarDate,
    Steps,
    cents,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    expense,
    group,
    instant,
    member,
    named_split,
    scenario,
)
from scenarios.fixtures.maya_and_jo import jo, maya


@scenario(id="splits.recalculation_limit", start=circle("Home", members=(maya, jo)))
def case_recalculation_limit() -> Steps:
    """Maya and Jo can revise 1,000 tolls once they give a one-cent fee its own split."""
    tolls = named_split("tolls")
    original = tolls.definition("original")
    revised = tolls.definition("revised")
    october = tolls.definition("october")
    parking = named_split("parking")
    equal = equal_weights(maya, jo)
    recorded = instant("2026-10-01 12:00Z")
    yield original.starts_on(day("2023-12-01"), weights=equal).recorded_by(maya, at=recorded)
    yield october.starts_on(day("2026-10-01"), weights=equal).recorded_by(maya, at=recorded)
    yield (
        parking.definition("garage")
        .starts_on(day("2024-02-01"), weights=equal)
        .recorded_by(maya, at=recorded)
    )

    for i in range(1_000):
        toll_date = CalendarDate(date(2024, 1, 1) + timedelta(days=i))
        yield maya.pays_for(f"toll-{i + 1}", dollars(4), on=toll_date, split=tolls).recorded_by(
            maya, at=recorded
        )

    # Neither the next definition's first toll nor parking belongs to the change.
    yield maya.pays_for("october-toll", dollars(4), on=day("2026-10-01"), split=tolls).recorded_by(
        maya, at=recorded
    )
    yield maya.pays_for("garage", dollars(4), on=day("2024-02-01"), split=parking).recorded_by(
        maya, at=recorded
    )
    fee = expense("fee")
    yield maya.pays_for(fee.id, cents(1), on=day("2024-01-01"), split=tolls).recorded_by(
        maya, at=recorded
    )

    # Report problems with the agreement even when it would cover 1,001 expenses.
    yield (
        original.starts_on(day("2024-01-01"), weights=equal)
        .recorded_by(jo, at=recorded)
        .expect_rejection(because="Duplicate definition ID in this circle.")
    )
    yield (
        revised.starts_on(day("2023-12-01"), weights=equal)
        .recorded_by(jo, at=recorded)
        .expect_rejection(because="Duplicate split and date in this circle.")
    )
    with_guest = equal_weights(maya, member("Guest", id=99))
    for proposal in (
        revised.starts_on(day("2024-01-01"), weights=with_guest),
        original.correct(weights=with_guest),
    ):
        yield proposal.recorded_by(jo, at=recorded).expect_rejection(
            because="Every split participant must belong to the circle."
        )

    # Maya gets the cent under both 50/50 and 75/25, but the fee still counts.
    revised_weights = {maya: 3, jo: 1}
    reason = "A named split change cannot affect more than 1,000 expenses."
    yield (
        original.correct(weights=revised_weights)
        .recorded_by(jo, at=instant("2026-10-01 12:01Z"))
        .expect_rejection(because=reason)
        .focus_on(jo)
    )
    change = revised.starts_on(day("2024-01-01"), weights=revised_weights)
    yield change.recorded_by(jo, at=instant("2026-10-01 12:02Z")).expect_rejection(because=reason)
    # Switching all 1,001 expenses to a new definition counts even if it repeats 50/50.
    yield (
        revised.starts_on(day("2024-01-01"), weights=equal)
        .recorded_by(jo, at=instant("2026-10-01 12:02:30Z"))
        .expect_rejection(because=reason)
    )
    yield expect(
        group.has_edit_count(1_006),
        fee.uses_definition(original),
        fee.has_shares({maya: cents(1), jo: cents(0)}),
        expense("toll-1").uses_definition(original),
        jo.owes(dollars(2_004)),
    )

    yield fee.correct(final_cost=cents(1), split=equal).recorded_by(
        maya, at=instant("2026-10-01 12:03Z")
    )
    yield change.recorded_by(jo, at=instant("2026-10-01 12:04Z"))
    yield expect(
        expense("toll-1").uses_definition(revised),
        expense("toll-1000").has_shares({maya: dollars(3), jo: dollars(1)}),
        expense("october-toll").uses_definition(october),
        jo.owes(dollars(1_004)),
    )

    yield revised.correct(weights={maya: 1, jo: 3}).recorded_by(jo, at=instant("2026-10-01 12:05Z"))
    yield expect(
        group.has_edit_count(1_009),
        expense("toll-1").has_shares({maya: dollars(1), jo: dollars(3)}),
        fee.has_shares({maya: cents(1), jo: cents(0)}),
        jo.owes(dollars(3_004)),
    )

    # With 1,001 tolls, rescaling the same definition from 1:3 to 2:6 affects none.
    last = expense("toll-1001")
    yield maya.pays_for(last.id, dollars(4), on=day("2026-09-30"), split=tolls).recorded_by(
        maya, at=instant("2026-10-01 12:06Z")
    )
    yield revised.correct(weights={jo: 6, maya: 2}).recorded_by(jo, at=instant("2026-10-01 12:07Z"))
    yield (
        revised.correct(weights={jo: 6})
        .recorded_by(jo, at=instant("2026-10-01 12:08Z"))
        .expect_rejection(because=reason)
    )
    yield expect(
        group.has_edit_count(1_011),
        last.uses_definition(revised),
        last.has_shares({maya: dollars(1), jo: dollars(3)}),
        jo.owes(dollars(3_007)),
    )
