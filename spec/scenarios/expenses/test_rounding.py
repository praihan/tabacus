"""Give leftover cents to the largest fractional remainders. Lower member IDs break ties.

Related design

- [Rounding proportional shares](../../design/splits.md#rounding)
- [Member order](../../design/groups.md#identity)
"""

from casebook import (
    Steps,
    cents,
    circle,
    day,
    equal_shares,
    expect,
    expense,
    instant,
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
        .starts_on(day("2026-09-01"), weights=equal_shares(jo, maya))
        .recorded_by(jo, at=instant("2026-09-01 16:00Z"))
    )
    yield jo.pays_for(
        one_cent_expense.id, cents(1), on=day("2026-09-01"), split=halves
    ).recorded_by(jo, at=instant("2026-09-01 17:00Z"))

    yield expect(
        one_cent_expense.has_shares({maya: cents(1), jo: cents(0)}),
        maya.owes(cents(1)),
        jo.can_collect(cents(1)),
    )


@scenario(id="expenses.payer_outside_split_and_tied_remainders", start=studio)
def case_rounding_tie_and_nonparticipant_payer() -> Steps:
    """Lee covers $10.01 for Bo and Ana, and Ana's lower ID gets the odd cent"""
    yield (
        paint.definition("may")
        .starts_on(day("2026-05-01"), weights=equal_shares(bo, ana))
        .recorded_by(bo, at=instant("2026-05-01 10:00Z"))
    )
    yield lee.pays_for(
        paint_expense.id, cents(1_001), on=day("2026-05-01"), split=paint
    ).recorded_by(lee, at=instant("2026-05-01 11:00Z"))

    yield expect(
        paint_expense.has_shares({ana: cents(501), bo: cents(500)}),
        ana.owes(cents(501)),
        bo.owes(cents(500)),
        lee.can_collect(cents(1_001)),
    )


@scenario(id="expenses.largest_remainder_first", start=studio)
def case_largest_remainder_first() -> Steps:
    """Bo gets the last cent for a larger remainder even though Ana has the lower ID"""
    yield (
        paint.definition("june")
        .starts_on(day("2026-06-01"), weights={ana: 1, bo: 2})
        .recorded_by(bo, at=instant("2026-06-01 10:00Z"))
    )
    yield lee.pays_for(paint_expense.id, cents(100), on=day("2026-06-01"), split=paint).recorded_by(
        lee, at=instant("2026-06-01 11:00Z")
    )

    yield expect(paint_expense.has_shares({ana: cents(33), bo: cents(67)}))


@scenario(id="expenses.two_leftover_cents", start=studio)
def case_two_extra_cents() -> Steps:
    """Five cents split three ways gives Ana and Bo two cents each and Lee one.

    Lee is listed first. Ana and Bo get the extra cents because their member IDs are lower.
    """
    fee = expense("fee")
    yield lee.pays_for(
        fee.id, cents(5), on=day("2026-11-07"), split=equal_shares(lee, bo, ana)
    ).recorded_by(lee, at=instant("2026-11-07 12:00Z"))

    yield expect(fee.has_shares({ana: cents(2), bo: cents(2), lee: cents(1)}))
