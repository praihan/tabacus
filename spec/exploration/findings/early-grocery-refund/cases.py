"""Observed settlement costs when a household returns or carries a grocery advance."""

from casebook import (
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
    payment,
    scenario,
    step,
    transfer,
)
from casebook.declaration.vocabulary import RecordedAction

maya, jo, leo = member("Maya", id=1), member("Jo", id=2), member("Leo", id=3)
home = circle("Household groceries", members=(maya, jo, leo))
groceries = expense("groceries")
advance = payment("leo-groceries")
saturday = day("2026-12-12")
sunday = day("2026-12-13")


def grocery_advance() -> Steps:
    yield groceries.charge(
        dollars(90),
        on=saturday,
        paid_by={maya: dollars(60), jo: dollars(30)},
        split=equal_shares(maya, jo, leo),
    ).recorded_by(jo, at=instant("2026-12-12 12:00Z"))
    yield expect(group.suggests(transfer(leo, maya, dollars(30))))
    yield leo.pays(maya, dollars(40), on=saturday, id=advance.id).recorded_by(
        leo, at=instant("2026-12-12 13:00Z")
    )
    yield expect(group.suggests(transfer(maya, leo, dollars(10))))


def return_advance() -> RecordedAction:
    return maya.pays(leo, dollars(10), on=saturday, id="return").recorded_by(
        maya, at=instant("2026-12-12 14:00Z")
    )


@step
def correct_bill(jo_paid: int) -> Steps:
    contributions = {maya: dollars(60), jo: dollars(jo_paid)}
    yield groceries.correct_charge(dollars(60 + jo_paid), paid_by=contributions).recorded_by(
        jo, at=instant("2026-12-13 10:00Z")
    )
    yield expect(
        groceries.has_contributions(contributions),
        advance.has_amount(dollars(40)),
    )


@scenario(id="groceries.carry_the_advance", start=home)
def case_carry_advance() -> Steps:
    """Leo's $40 covers the corrected share and Maya alone pays Jo $20."""
    yield from grocery_advance()
    yield correct_bill(jo_paid=60).focus_on(leo)
    yield expect(
        leo.is_settled(),
        group.suggests(transfer(maya, jo, dollars(20))),
    )
    yield maya.pays(jo, dollars(20), on=sunday, id="maya-jo").recorded_by(
        maya, at=instant("2026-12-13 11:00Z")
    )
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(1, sender=leo),
        group.has_payment_total(dollars(40), sender=leo),
    )


@scenario(id="groceries.return_the_advance", start=home)
def case_return_advance() -> Steps:
    """Returning the $10 on Saturday means Leo must pay $10 again on Sunday."""
    yield from grocery_advance()
    yield return_advance()
    yield expect(group.everyone_is_settled())
    yield correct_bill(jo_paid=60).focus_on(leo)
    yield expect(
        payment("return").has_amount(dollars(10)),
        group.suggests(transfer(maya, jo, dollars(10)), transfer(leo, jo, dollars(10))),
    )
    yield maya.pays(jo, dollars(10), on=sunday, id="maya-jo").recorded_by(
        maya, at=instant("2026-12-13 11:00Z")
    )
    yield leo.pays(jo, dollars(10), on=sunday, id="leo-jo").recorded_by(
        leo, at=instant("2026-12-13 12:00Z")
    )
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(2, sender=leo),
        group.has_payment_total(dollars(50), sender=leo),
    )


@scenario(id="groceries.some_advance_remains", start=home)
def case_some_advance_remains() -> Steps:
    """A smaller correction leaves $5 of Leo's advance available."""
    yield from grocery_advance()
    yield correct_bill(jo_paid=45)
    yield expect(
        leo.can_collect(dollars(5)),
        group.suggests(transfer(maya, jo, dollars(10)), transfer(maya, leo, dollars(5))),
    )
