from scenarios.casebook import (
    Steps,
    cents,
    circle,
    equal_shares,
    expect,
    expense,
    member,
    named_split,
    scenario,
)

ana, bo, lee = member("Ana", id=2), member("Bo", id=5), member("Lee", id=9)
studio = circle("Studio", members=(lee, bo, ana))
paint = named_split("paint")
paint_expense = expense("paint-bill")

maya = member("Maya", id=1)
jo = member("Jo", id=2)
home = circle("Home", members=(maya, jo))

one_cent_expense = expense("one-cent")
halves = named_split("halves")


@scenario(id="expenses.one_cent_split", start=home)
def case_one_cent_split() -> Steps:
    """Jo pays one cent and Maya's lower ID gives her the entire share"""
    yield (
        halves.definition("equal")
        .starts_on("2026-09-01", shares=equal_shares(jo, maya))
        .recorded_by(jo, at="2026-09-01T16:00:00Z")
    )
    yield jo.covers_bill(one_cent_expense.id, cents(1), on="2026-09-01", split=halves).recorded_by(
        jo, at="2026-09-01T17:00:00Z"
    )

    yield expect(one_cent_expense).has_shares({maya: cents(1), jo: cents(0)})
    yield expect(maya).owes(cents(1))
    yield expect(jo).can_collect(cents(1))


@scenario(id="expenses.payer_outside_split_and_tied_remainders", start=studio)
def case_rounding_tie_and_nonparticipant_payer() -> Steps:
    """Lee covers $10.01 for Bo and Ana, and Ana's lower ID gets the odd cent"""
    yield (
        paint.definition("may")
        .starts_on("2026-05-01", shares=equal_shares(bo, ana))
        .recorded_by(bo, at="2026-05-01T10:00:00Z")
    )
    yield lee.covers_bill(paint_expense.id, cents(1_001), on="2026-05-01", split=paint).recorded_by(
        lee, at="2026-05-01T11:00:00Z"
    )

    yield expect(paint_expense).has_shares({ana: cents(501), bo: cents(500)})
    yield expect(ana).owes(cents(501))
    yield expect(bo).owes(cents(500))
    yield expect(lee).can_collect(cents(1_001))


@scenario(id="expenses.largest_remainder_first", start=studio)
def case_largest_remainder_first() -> Steps:
    """Bo gets the last cent for a larger remainder even though Ana has the lower ID"""
    yield (
        paint.definition("june")
        .starts_on("2026-06-01", shares={ana: 1, bo: 2})
        .recorded_by(bo, at="2026-06-01T10:00:00Z")
    )
    yield lee.covers_bill(paint_expense.id, cents(100), on="2026-06-01", split=paint).recorded_by(
        lee, at="2026-06-01T11:00:00Z"
    )

    yield expect(paint_expense).has_shares({ana: cents(33), bo: cents(67)})
