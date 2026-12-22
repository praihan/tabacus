"""Give leftover cents to the largest fractional remainders. Lower member IDs break ties.

Related design

- [Rounding proportional shares](../../design/splits.md#rounding)
- [Correcting a charge](../../design/expenses.md#corrections)
- [Member order](../../design/groups.md#identity)
"""

from casebook import (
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
    suggested_payment,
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
        .starts_on(day("2026-09-01"), weights=equal_weights(jo, maya))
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


@scenario(id="expenses.tool_hire", start=circle("Workshop", members=(maya, jo)))
def case_tool_hire() -> Steps:
    """Jo's half rounds to zero on a one-cent typo and becomes $60 when Maya fixes the price."""
    tools = expense("tools")
    yield maya.pays_for(
        tools.id, cents(1), on=day("2026-09-04"), split=equal_weights(jo, maya)
    ).recorded_by(maya, at=instant("2026-09-04 10:00Z"))
    yield expect(
        tools.has_contributions({maya: cents(1)}),
        tools.has_shares({maya: cents(1), jo: cents(0)}),
        group.everyone_is_settled(),
        group.suggests(),
    )

    yield (
        tools.correct(dollars(120)).recorded_by(maya, at=instant("2026-09-04 10:03Z")).focus_on(jo)
    )
    yield expect(
        tools.has_contributions({maya: dollars(120)}),
        tools.has_shares({maya: dollars(60), jo: dollars(60)}),
        group.has_payment_count(0),
        jo.owes(dollars(60)),
        maya.can_collect(dollars(60)),
        group.suggests(suggested_payment(jo, maya, dollars(60))),
    )


@scenario(id="expenses.payer_outside_split_and_tied_remainders", start=studio)
def case_rounding_tie_and_nonparticipant_payer() -> Steps:
    """Lee covers $10.01 for Bo and Ana, and Ana's lower ID gets the odd cent"""
    yield (
        paint.definition("may")
        .starts_on(day("2026-05-01"), weights=equal_weights(bo, ana))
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
        fee.id, cents(5), on=day("2026-11-07"), split=equal_weights(lee, bo, ana)
    ).recorded_by(lee, at=instant("2026-11-07 12:00Z"))

    yield expect(fee.has_shares({ana: cents(2), bo: cents(2), lee: cents(1)}))


gardeners = tuple(member(name, id=i) for i, name in enumerate(("Ana", "Bo", "Cy", "Dev"), 1))
garden = circle("Garden", members=gardeners)


@scenario(id="expenses.two_distinct_remainders", start=garden)
def case_two_distinct_remainders() -> Steps:
    """Cy takes five plants and gets the second leftover cent ahead of Ana, who takes six.

    A $60 tray contains 21 plants. After rounding down, the fractions
    of a cent are 6/21 for Ana, 9/21 for Bo, 12/21 for Cy and 15/21
    for Dev. Dev and Cy each take one more cent.
    """
    ana, bo, cy, dev = gardeners
    tray = expense("seedlings")
    cards = {ana: dollars(40), bo: dollars(20)}
    yield (
        tray.costs(
            dollars(60),
            on=day("2026-05-02"),
            contributions=cards,
            split={ana: 6, bo: 2, cy: 5, dev: 8},
        )
        .recorded_by(bo, at=instant("2026-05-02 12:00Z"))
        .focus_on(cy)
    )
    yield expect(
        tray.has_contributions(cards),
        tray.has_shares({ana: cents(1714), bo: cents(571), cy: cents(1429), dev: cents(2286)}),
        ana.can_collect(cents(2286)),
        bo.can_collect(cents(1429)),
        cy.owes(cents(1429)),
        dev.owes(cents(2286)),
        group.suggests(
            suggested_payment(cy, bo, cents(1429)), suggested_payment(dev, ana, cents(2286))
        ),
    )


@scenario(id="expenses.last_cent_tie", start=garden)
def case_last_cent_tie() -> Steps:
    """Bo paid for seven of the 21 plants. Only Cy and Dev owe Ana.

    After rounding down, Ana has 18/21 of a cent left, Bo has none,
    and Cy and Dev have 12/21 each. Ana takes the first spare cent.
    Cy takes the second despite Dev appearing first on the order.
    """
    ana, bo, cy, dev = gardeners
    tray = expense("flowers")
    cards = {ana: dollars(60), bo: dollars(30)}
    yield (
        tray.costs(
            dollars(90),
            on=day("2026-05-09"),
            contributions=cards,
            split={dev: 1, cy: 8, bo: 7, ana: 5},
        )
        .recorded_by(bo, at=instant("2026-05-09 12:00Z"))
        .focus_on(bo, note="Bo's seven plants cost exactly $30.")
    )
    yield expect(
        tray.has_contributions(cards),
        tray.has_shares({ana: cents(2143), bo: dollars(30), cy: cents(3429), dev: cents(428)}),
        ana.can_collect(cents(3857)),
        bo.is_settled(),
        cy.owes(cents(3429)),
        dev.owes(cents(428)),
        group.suggests(
            suggested_payment(cy, ana, cents(3429)), suggested_payment(dev, ana, cents(428))
        ),
    )
