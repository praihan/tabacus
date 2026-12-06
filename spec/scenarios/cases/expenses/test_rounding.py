from scenarios.casebook import (
    Scenario,
    bill,
    circle,
    equal_shares,
    expect,
    member,
    named_split,
)
from scenarios.fixtures.household import home, jo, maya

ana, bo, lee = member("Ana", id=2), member("Bo", id=5), member("Lee", id=9)
studio = circle("Studio", members=(lee, bo, ana))
paint = named_split("paint")
paint_bill = bill("paint-bill")

one_cent_bill = bill("one-cent")
halves = named_split("halves")
case_one_cent_split = Scenario(
    id="expenses.one_cent_split",
    title="Jo pays one cent and Maya's lower ID gives her the entire share",
    start=home,
    steps=(
        halves.definition("equal")
        .starts_on("2026-09-01", shares=equal_shares(jo, maya))
        .recorded_by(jo, at="2026-09-01T16:00:00Z"),
        jo.covers_bill(one_cent_bill.id, 1, on="2026-09-01", split=halves).recorded_by(
            jo, at="2026-09-01T17:00:00Z"
        ),
        expect(one_cent_bill).has_shares({maya: 1, jo: 0}),
        expect(maya).owes(1),
        expect(jo).can_collect(1),
    ),
)

case_rounding_tie_and_nonparticipant_payer = Scenario(
    id="expenses.payer_outside_split_and_tied_remainders",
    title="Lee covers $10.01 for Bo and Ana, and Ana's lower ID gets the odd cent",
    start=studio,
    steps=(
        paint.definition("may")
        .starts_on("2026-05-01", shares=equal_shares(bo, ana))
        .recorded_by(bo, at="2026-05-01T10:00:00Z"),
        lee.covers_bill(paint_bill.id, 1_001, on="2026-05-01", split=paint).recorded_by(
            lee, at="2026-05-01T11:00:00Z"
        ),
        expect(paint_bill).has_shares({ana: 501, bo: 500}),
        expect(ana).owes(501),
        expect(bo).owes(500),
        expect(lee).can_collect(1_001),
    ),
)

case_largest_remainder_first = Scenario(
    id="expenses.largest_remainder_first",
    title="Bo gets the last cent for a larger remainder even though Ana has the lower ID",
    start=studio,
    steps=(
        paint.definition("june")
        .starts_on("2026-06-01", shares={ana: 1, bo: 2})
        .recorded_by(bo, at="2026-06-01T10:00:00Z"),
        lee.covers_bill(paint_bill.id, 100, on="2026-06-01", split=paint).recorded_by(
            lee, at="2026-06-01T11:00:00Z"
        ),
        expect(paint_bill).has_shares({ana: 33, bo: 67}),
    ),
)
