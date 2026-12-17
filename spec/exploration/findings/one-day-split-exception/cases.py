"""Only Saturday should change when a house corrects a settled temporary meal agreement."""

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
    named_split,
    payment,
    scenario,
    transfer,
)
from casebook.declaration.vocabulary import RecordedAction

maya, jo = member("Maya", id=1), member("Jo", id=2)
home = circle("House meals", members=(maya, jo))
meals = named_split("meals")
usual, special, restored = (meals.definition(key) for key in ("usual", "saturday", "sunday"))
both = equal_shares(maya, jo)
sat, sun, mon, tue = (day(f"2026-12-{d}") for d in (12, 13, 14, 15))
dinners = (("saturday", sat), ("sunday", sun), ("monday", mon))


def booked() -> Steps:
    yield usual.starts_on(day("2026-12-01"), weights=both).recorded_by(
        maya, at=instant("2026-12-01 08:00Z")
    )
    for index, (key, date) in enumerate(dinners, 12):
        yield maya.pays_for(key, dollars(60), on=date, split=meals).recorded_by(
            maya, at=instant(f"2026-12-{index} 18:00Z")
        )
    yield jo.pays(maya, dollars(90), on=mon, id="three-dinners").recorded_by(
        jo, at=instant("2026-12-14 20:00Z")
    )
    yield expect(group.everyone_is_settled())


def exception(h: int) -> RecordedAction:
    return special.starts_on(sat, weights={maya: 1}).recorded_by(
        maya, at=instant(f"2026-12-15 {h:02}:00Z")
    )


def restore(h: int) -> RecordedAction:
    return restored.starts_on(sun, weights=both).recorded_by(
        jo, at=instant(f"2026-12-15 {h:02}:00Z")
    )


def correct_shares() -> Steps:
    yield expect(
        expense("saturday").uses_definition(special),
        expense("saturday").has_shares({maya: dollars(60)}),
    )
    for key in ("sunday", "monday"):
        yield expect(
            expense(key).uses_definition(restored),
            expense(key).has_shares({maya: dollars(30), jo: dollars(30)}),
        )
    yield expect(payment("three-dinners").has_amount(dollars(90)))


@scenario(id="meals.restore_day_before_adding_exception", start=home)
def case_restore_first() -> Steps:
    """Setting the end of the exception first exposes just the intended $30 return."""
    yield from booked()
    yield restore(9)
    yield expect(group.everyone_is_settled())
    yield exception(10)
    yield from correct_shares()
    yield expect(group.suggests(transfer(maya, jo, dollars(30))))
    yield maya.pays(jo, dollars(30), on=tue, id="saturday-return").recorded_by(
        maya, at=instant("2026-12-15 10:30Z")
    )
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(1, after=payment("three-dinners")),
        group.has_payment_total(dollars(30), after=payment("three-dinners")),
    )


@scenario(id="meals.pay_after_exception_first", start=home)
def case_exception_first() -> Steps:
    """Paying the interim $90 suggestion costs two transfers totalling $150."""
    yield from booked()
    yield exception(9).focus_on(jo)
    for key, date in dinners:
        yield expect(expense(key).has_shares({maya: dollars(60)}))
    yield expect(group.suggests(transfer(maya, jo, dollars(90))))
    yield maya.pays(jo, dollars(90), on=tue, id="return").recorded_by(
        maya, at=instant("2026-12-15 09:30Z")
    )
    yield expect(group.everyone_is_settled())
    yield restore(10)
    yield from correct_shares()
    yield expect(group.suggests(transfer(jo, maya, dollars(60))))
    yield jo.pays(maya, dollars(60), on=tue, id="restore-two-shares").recorded_by(
        jo, at=instant("2026-12-15 10:30Z")
    )
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(2, after=payment("three-dinners")),
        group.has_payment_total(dollars(150), after=payment("three-dinners")),
    )


@scenario(id="meals.wait_for_both_dated_changes", start=home)
def case_wait_for_both() -> Steps:
    """Adding the exception first also gives the $30 return when neither member pays between saves."""
    yield from booked()
    yield exception(9)
    yield expect(group.suggests(transfer(maya, jo, dollars(90))))
    yield restore(10).focus_on(jo)
    yield from correct_shares()
    yield expect(
        group.suggests(transfer(maya, jo, dollars(30))),
        group.has_payment_count(0, after=payment("three-dinners")),
        group.has_payment_total(dollars(0), after=payment("three-dinners")),
    )


@scenario(id="meals.restored_usual_is_a_separate_definition", start=home)
def case_restore_does_not_follow_old_terms() -> Steps:
    """Correcting the original ordinary rule updates Friday, leaving Sunday's restored copy separate."""
    yield usual.starts_on(day("2026-12-01"), weights=both).recorded_by(
        maya, at=instant("2026-12-01 08:00Z")
    )
    yield special.starts_on(sat, weights={maya: 1}).recorded_by(
        maya, at=instant("2026-12-12 08:00Z")
    )
    yield restored.starts_on(sun, weights=both).recorded_by(jo, at=instant("2026-12-13 08:00Z"))
    for hour, (key, date) in enumerate((("friday", day("2026-12-11")), *dinners), 10):
        yield maya.pays_for(key, dollars(60), on=date, split=meals).recorded_by(
            maya, at=instant(f"2026-12-15 {hour:02}:00Z")
        )
    yield jo.pays(maya, dollars(90), on=mon, id="ordinary-shares").recorded_by(
        jo, at=instant("2026-12-15 16:00Z")
    )
    yield expect(group.everyone_is_settled())
    corrected = {maya: 2, jo: 1}
    yield usual.correct_to(weights=corrected).recorded_by(jo, at=instant("2026-12-16 09:00Z"))
    yield expect(
        expense("friday").has_shares({maya: dollars(40), jo: dollars(20)}),
        expense("saturday").has_shares({maya: dollars(60)}),
    )
    for key in ("sunday", "monday"):
        yield expect(expense(key).has_shares({maya: dollars(30), jo: dollars(30)}))
    yield expect(group.suggests(transfer(maya, jo, dollars(10))))
    yield restored.correct_to(weights=corrected).recorded_by(jo, at=instant("2026-12-16 09:05Z"))
    for key in ("sunday", "monday"):
        yield expect(expense(key).has_shares({maya: dollars(40), jo: dollars(20)}))
    yield expect(
        payment("ordinary-shares").has_amount(dollars(90)),
        group.suggests(transfer(maya, jo, dollars(30))),
    )


@scenario(id="meals.one_off_treat_preserves_ordinary_terms", start=home)
def case_one_off_exception() -> Steps:
    """A Saturday-specific one-off leaves one ordinary agreement for Friday, Sunday and Monday."""
    yield usual.starts_on(day("2026-12-01"), weights=both).recorded_by(
        maya, at=instant("2026-12-01 08:00Z")
    )
    for hour, (key, date) in enumerate((("friday", day("2026-12-11")), *dinners), 10):
        split = {maya: 1} if key == "saturday" else meals
        yield maya.pays_for(key, dollars(60), on=date, split=split).recorded_by(
            maya, at=instant(f"2026-12-15 {hour:02}:00Z")
        )
    yield jo.pays(maya, dollars(90), on=mon, id="ordinary-shares").recorded_by(
        jo, at=instant("2026-12-15 16:00Z")
    )
    yield expect(group.everyone_is_settled())
    yield usual.correct_to(weights={maya: 2, jo: 1}).recorded_by(
        jo, at=instant("2026-12-16 09:00Z")
    )
    yield expect(expense("saturday").has_shares({maya: dollars(60)}))
    for key in ("friday", "sunday", "monday"):
        yield expect(expense(key).has_shares({maya: dollars(40), jo: dollars(20)}))
    yield expect(
        payment("ordinary-shares").has_amount(dollars(90)),
        group.suggests(transfer(maya, jo, dollars(30))),
    )
