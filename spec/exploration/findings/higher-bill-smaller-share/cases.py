"""A price correction changes who gets the leftover cents on one settled receipt."""

from casebook import (
    Fixture,
    Steps,
    cents,
    circle,
    day,
    expect,
    expense,
    group,
    instant,
    member,
    payment,
    scenario,
    transfer,
)

maya, jo, leo = member("Maya", id=1), member("Jo", id=2), member("Leo", id=3)
groceries = expense("groceries")
friday = day("2026-12-11")
corrected_at = instant("2026-12-12 10:00Z")

settled = Fixture(
    id="groceries.settled",
    title="Jo and Leo reimbursed Maya for their shares of $70.03",
    start=circle("Household", members=(maya, jo, leo)),
    steps=(
        maya.pays_for(
            groceries.id, cents(7_003), on=friday, split={maya: 3, jo: 3, leo: 1}
        ).recorded_by(maya, at=instant("2026-12-11 14:00Z")),
        jo.pays(maya, cents(3_001), on=friday, id="jo-paid").recorded_by(
            jo, at=instant("2026-12-11 15:00Z")
        ),
        leo.pays(maya, cents(1_001), on=friday, id="leo-paid").recorded_by(
            leo, at=instant("2026-12-11 15:05Z")
        ),
    ),
)

before_correction = expect(
    groceries.has_shares({maya: cents(3_001), jo: cents(3_001), leo: cents(1_001)}),
    group.everyone_is_settled(),
    group.suggests(),
)
original_payments = expect(
    payment("jo-paid").has_amount(cents(3_001)),
    payment("leo-paid").has_amount(cents(1_001)),
)


@scenario(id="groceries.one_cent_more", start=settled)
def case_one_cent_more() -> Steps:
    """Raising the bill to $70.04 leaves Leo a penny to collect from Jo."""
    yield before_correction
    yield groceries.correct_charge(cents(7_004)).recorded_by(maya, at=corrected_at).focus_on(leo)
    yield original_payments
    yield expect(
        groceries.has_contributions({maya: cents(7_004)}),
        groceries.has_shares({maya: cents(3_002), jo: cents(3_002), leo: cents(1_000)}),
        maya.is_settled(),
        jo.owes(cents(1)),
        leo.can_collect(cents(1)),
        group.suggests(transfer(jo, leo, cents(1))),
    )


@scenario(id="groceries.two_cents_more", start=settled)
def case_two_cents_more() -> Steps:
    """Raising the bill to $70.05 keeps Leo settled and sends Jo’s penny to Maya."""
    yield before_correction
    yield groceries.correct_charge(cents(7_005)).recorded_by(maya, at=corrected_at).focus_on(leo)
    yield original_payments
    yield expect(
        groceries.has_contributions({maya: cents(7_005)}),
        groceries.has_shares({maya: cents(3_002), jo: cents(3_002), leo: cents(1_001)}),
        maya.can_collect(cents(1)),
        jo.owes(cents(1)),
        leo.is_settled(),
        group.suggests(transfer(jo, maya, cents(1))),
    )
