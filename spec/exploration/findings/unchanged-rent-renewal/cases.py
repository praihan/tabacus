"""A late renewal repeats the old percentages but determines which bills can change later."""

from casebook import (
    CalendarDate,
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
rent = named_split("rent")
original = rent.definition("september")
renewal = rent.definition("october")
winter = rent.definition("november")
september, october, november = expense("sep"), expense("oct"), expense("nov")
halves = equal_shares(maya, jo)
half_each = {maya: dollars(500), jo: dollars(500)}
corrected = {maya: dollars(400), jo: dollars(600)}
advance = payment("rent-payment")

paid = Fixture(
    id="rent.paid",
    title="Maya paid three $1,000 bills. Jo sent her $1,400.",
    start=circle("Home", members=(maya, jo)),
    steps=(
        original.starts_on(day("2026-09-01"), weights=halves).recorded_by(
            maya, at=instant("2026-09-01 09:00Z")
        ),
        winter.starts_on(day("2026-11-01"), weights={maya: 3, jo: 1}).recorded_by(
            jo, at=instant("2026-11-01 10:00Z")
        ),
        *(
            maya.pays_for(bill.id, dollars(1_000), on=day(date), split=rent).recorded_by(
                maya, at=instant("2026-11-05 10:00Z")
            )
            for bill, date in (
                (september, "2026-09-01"),
                (october, "2026-10-01"),
                (november, "2026-11-01"),
            )
        ),
        jo.pays(maya, dollars(1_400), on=day("2026-11-05"), id=advance.id).recorded_by(
            jo, at=instant("2026-11-05 10:15Z")
        ),
    ),
)

unchanged = expect(
    september.uses_definition(original),
    november.uses_definition(winter),
    november.has_shares({maya: dollars(750), jo: dollars(250)}),
    advance.has_amount(dollars(1_400)),
    group.has_payment_count(1),
    group.has_payment_total(dollars(1_400), sender=jo, recipient=maya),
)
before_correction = expect(
    september.has_shares(half_each),
    october.has_shares(half_each),
    jo.can_collect(dollars(150)),
    maya.owes(dollars(150)),
    group.suggests(transfer(maya, jo, dollars(150))),
)


def correct_rent(start: CalendarDate, october_terms: DatedDefinition) -> Steps:
    """Enter the missing renewal, then correct the original 50/50 entry to 40/60."""
    yield expect(october.uses_definition(original))
    yield before_correction
    yield unchanged

    entry = renewal.starts_on(start, weights=halves).recorded_by(
        jo, at=instant("2026-11-05 11:00Z")
    )
    yield entry
    yield expect(october.uses_definition(october_terms), group.has_history(*paid.steps, entry))
    yield before_correction
    yield unchanged

    yield (
        original.correct_to(weights={maya: 2, jo: 3})
        .recorded_by(maya, at=instant("2026-11-05 12:00Z"))
        .focus_on(jo)
    )
    yield unchanged
    yield expect(september.has_shares(corrected), october.uses_definition(october_terms))


@scenario(id="rent.renew_on_bill_date", start=paid)
def case_renew_on_bill_date() -> Steps:
    """The October 1 renewal keeps October at 50/50. Jo can collect $50."""
    yield from correct_rent(day("2026-10-01"), renewal)
    yield expect(
        october.has_shares(half_each),
        jo.can_collect(dollars(50)),
        maya.owes(dollars(50)),
        group.suggests(transfer(maya, jo, dollars(50))),
    )


@scenario(id="rent.renew_day_after", start=paid)
def case_renew_day_after() -> Steps:
    """The October 2 renewal leaves October's bill under September's rule. Jo owes $50."""
    yield from correct_rent(day("2026-10-02"), original)
    yield expect(
        october.has_shares(corrected),
        jo.owes(dollars(50)),
        maya.can_collect(dollars(50)),
        group.suggests(transfer(jo, maya, dollars(50))),
    )
