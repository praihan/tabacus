"""Check the initial ledger, two possible schedules and the scope of separate rejections."""

from casebook import (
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
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
studio = circle("Studio", members=(maya, jo))
space = named_split("space")
equal = space.definition("equal")
quarter = space.definition("trial-week")
renewal = space.definition("renewal")
morning, night, booking = expense("morning"), expense("night"), expense("booking")
first, second, eighth = day("2026-12-01"), day("2026-12-02"), day("2026-12-08")
halves = equal_shares(maya, jo)
zero = {maya: dollars(0), jo: dollars(0)}
at = instant("2026-12-12 12:00Z")
start = equal.starts_on(first, weights=halves).recorded_by(maya, at=at)
trial = quarter.starts_on(second, weights={maya: 3, jo: 1}).recorded_by(jo, at=at)
late = equal.starts_on(eighth, weights=halves).recorded_by(maya, at=at)
fee = maya.pays_for(booking.id, dollars(400), on=eighth, split=space).recorded_by(maya, at=at)
paid = jo.pays(maya, dollars(100), on=eighth, id="repaid").recorded_by(jo, at=at)
early_bills = tuple(
    maya.pays_for(bill.id, dollars(0), on=first, split=space).recorded_by(maya, at=at)
    for bill in (morning, night)
)
free = expect(
    morning.has_shares(zero),
    night.has_shares(zero),
    morning.uses_definition(equal),
    night.uses_definition(equal),
)
balance = expect(
    booking.has_shares({maya: dollars(200), jo: dollars(200)}),
    group.has_payment_count(1),
    group.has_payment_total(dollars(100), sender=jo, recipient=maya),
    jo.owes(dollars(100)),
    maya.can_collect(dollars(100)),
    group.suggests(transfer(jo, maya, dollars(100))),
)


@scenario(id="studio.add_renewal", start=studio)
def case_renewal() -> Steps:
    """Adding a new definition retains both free sessions and reopens Jo’s balance."""
    yield start
    yield from early_bills
    yield trial
    yield fee
    yield paid
    yield free
    yield expect(
        booking.uses_definition(quarter),
        booking.has_shares({maya: dollars(300), jo: dollars(100)}),
        group.has_history(start, *early_bills, trial, fee, paid),
        group.everyone_is_settled(),
        group.suggests(),
    )
    renewed = renewal.starts_on(eighth, weights=halves).recorded_by(jo, at=at)
    yield renewed.focus_on(jo)
    yield free
    yield balance
    yield expect(
        booking.uses_definition(renewal),
        group.has_history(start, *early_bills, trial, fee, paid, renewed),
    )


candidate = Fixture(
    id="studio.candidate",
    title="Separate reconstruction with 50/50 starting December 8 and no earlier definition than December 2.",
    start=studio,
    steps=(trial, late, fee, paid),
)


@scenario(id="studio.named", start=candidate)
def case_named() -> Steps:
    """The proposed dates fail each free bill separately. No definition is moved here."""
    yield balance
    yield expect(booking.uses_definition(equal))
    yield early_bills[0].expect_rejection(
        because="Expense 'morning' uses split 'space', which has no definition on or before 2026-12-01."
    )
    yield (
        early_bills[1]
        .expect_rejection(
            because="Expense 'night' uses split 'space', which has no definition on or before 2026-12-01."
        )
        .focus_on(jo)
    )
    yield expect(group.has_history(*candidate.steps))
    yield balance


@scenario(id="studio.one_off", start=candidate)
def case_one_off() -> Steps:
    """The proposed dates accommodate both free bills with their own splits."""
    sessions = tuple(
        maya.pays_for(bill.id, dollars(0), on=first, split=halves).recorded_by(maya, at=at)
        for bill in (morning, night)
    )
    yield sessions[0]
    yield sessions[1].focus_on(jo)
    yield expect(
        group.has_history(*candidate.steps, *sessions),
        morning.has_shares(zero),
        night.has_shares(zero),
        booking.uses_definition(equal),
    )
    yield balance
