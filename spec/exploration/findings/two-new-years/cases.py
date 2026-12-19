"""Two overnight bookings on opposite sides of an annual agreement change."""

from casebook import (
    DatedDefinition,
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
cabin = named_split("cabin")
old = cabin.definition("lease")
new = cabin.definition("renewal")
eve, first = expense("new-years-eve"), expense("new-years-day")
before, after = day("2025-12-31"), day("2026-01-01")
recorded = instant("2026-01-02 17:00Z")
weekend = Fixture(
    id="cabin.new_year",
    title="Two $400 nights straddle the change in Jo's share from a quarter to three quarters.",
    start=circle("Cabin", members=(maya, jo)),
    steps=(
        old.starts_on(day("2025-01-01"), weights={maya: 3, jo: 1}).recorded_by(
            maya, at=instant("2025-01-01 10:00Z")
        ),
        new.starts_on(after, weights={maya: 1, jo: 3}).recorded_by(
            maya, at=instant("2025-12-28 10:00Z")
        ),
        maya.pays_for(first.id, dollars(400), on=after, split=cabin).recorded_by(maya, at=recorded),
        maya.pays_for(eve.id, dollars(400), on=before, split=cabin).recorded_by(maya, at=recorded),
        jo.pays(maya, dollars(400), on=after, id="stay").recorded_by(jo, at=recorded),
    ),
)
december = eve.has_shares({maya: dollars(300), jo: dollars(100)})
january = first.has_shares({maya: dollars(100), jo: dollars(300)})
dates = expect(
    eve.uses_definition(old),
    first.uses_definition(new),
    payment("stay").was_paid_on(after),
    payment("stay").was_recorded_by(jo, at=recorded),
    group.has_payment_count(1),
    group.has_payment_total(dollars(400), sender=jo, recipient=maya),
)
half = {maya: dollars(200), jo: dollars(200)}


def correct_year(terms: DatedDefinition) -> Steps:
    """Maya corrects exactly one annual definition to equal shares."""
    yield dates
    yield expect(december, january, group.everyone_is_settled(), group.suggests())
    edit = terms.correct_to(weights=equal_shares(maya, jo)).recorded_by(
        maya, at=instant("2026-01-02 18:00Z")
    )
    yield edit.focus_on(jo)
    yield dates
    yield expect(group.has_history(*weekend.steps, edit))


@scenario(id="cabin.earlier_year", start=weekend)
def case_earlier_year() -> Steps:
    """Equal shares from January 1, 2025 raise Jo's cost for December 31."""
    yield from correct_year(old)
    yield expect(
        eve.has_shares(half),
        january,
        jo.owes(dollars(100)),
        maya.can_collect(dollars(100)),
        group.suggests(transfer(jo, maya, dollars(100))),
    )


@scenario(id="cabin.later_year", start=weekend)
def case_later_year() -> Steps:
    """Equal shares from January 1, 2026 lower Jo's cost for January 1."""
    yield from correct_year(new)
    yield expect(
        december,
        first.has_shares(half),
        maya.owes(dollars(100)),
        jo.can_collect(dollars(100)),
        group.suggests(transfer(maya, jo, dollars(100))),
    )
