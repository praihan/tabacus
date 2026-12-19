"""Compare two explicit bill dates at one recording instant."""

from casebook import (
    CalendarDate,
    Fixture,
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
    payment,
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
rent = named_split("rent")
halves, revised = rent.definition("halves"), rent.definition("revised")
bill, advance = expense("apartment"), payment("advance")
october, november = day("2026-10-31"), day("2026-11-01")
home = Fixture(
    id="rent.advance",
    title="Jo sends $800 toward rent before Maya pays the landlord.",
    start=circle("Home", members=(maya, jo)),
    steps=(
        halves.starts_on(day("2026-10-01"), weights=equal_shares(maya, jo)).recorded_by(
            maya, at=instant("2026-10-01 12:00Z")
        ),
        revised.starts_on(november, weights={maya: 7, jo: 3}).recorded_by(
            jo, at=instant("2026-10-25 12:00Z")
        ),
        jo.pays(maya, dollars(800), on=day("2026-10-30"), id=advance.id).recorded_by(
            maya, at=instant("2026-10-30 12:00Z")
        ),
    ),
)


def enter_rent(date: CalendarDate) -> Steps:
    """Jo records the bill at 01:30 where she is, 22:30 the previous day at home."""
    yield expect(jo.can_collect(dollars(800)), maya.owes(dollars(800)))
    charge = maya.pays_for(bill.id, dollars(2_000), on=date, split=rent)
    entry = charge.recorded_by(jo, at=instant("2026-11-01 01:30-04:00"))
    yield entry.focus_on(jo)
    same_entry = charge.recorded_by(jo, at=instant("2026-10-31 22:30-07:00"))
    yield expect(
        group.has_history(*home.steps, same_entry),
        bill.has_contributions({maya: dollars(2_000)}),
        advance.has_amount(dollars(800)),
        group.has_payment_count(1),
        group.has_payment_total(dollars(800), sender=jo, recipient=maya),
    )


@scenario(id="rent.away", start=home)
def case_away() -> Steps:
    """November 1 where Jo enters the bill gives her $200 to collect."""
    yield from enter_rent(november)
    yield expect(
        bill.uses_definition(revised),
        bill.has_shares({maya: dollars(1_400), jo: dollars(600)}),
        jo.can_collect(dollars(200)),
        maya.owes(dollars(200)),
        group.suggests(transfer(maya, jo, dollars(200))),
    )


@scenario(id="rent.at_home", start=home)
def case_at_home() -> Steps:
    """October 31 at the apartment leaves Jo owing $200."""
    yield from enter_rent(october)
    yield expect(
        bill.uses_definition(halves),
        bill.has_shares({maya: dollars(1_000), jo: dollars(1_000)}),
        jo.owes(dollars(200)),
        maya.can_collect(dollars(200)),
        group.suggests(transfer(jo, maya, dollars(200))),
    )
