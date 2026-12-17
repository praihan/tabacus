"""Observed balances when a recurring meal agreement changes between two meals."""

from casebook import (
    Steps,
    cents,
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
    step,
    transfer,
)
from casebook.declaration.vocabulary import ExpenseSplit, NamedSplit, RecordedAction
from tabacus_rules import CalendarDate

maya, jo, leo = member("Maya", id=1), member("Jo", id=2), member("Leo", id=3)
home = circle("House meals", members=(maya, jo, leo))
meals = named_split("meals")
night_shift = named_split("night-shift-meals")
three = equal_shares(maya, jo, leo)
two = equal_shares(maya, jo)
saturday, sunday = day("2026-12-12"), day("2026-12-13")
breakfast = expense("breakfast")


def settled_breakfast() -> Steps:
    yield (
        meals.definition("usual")
        .starts_on(day("2026-12-01"), weights=three)
        .recorded_by(maya, at=instant("2026-12-01 12:00Z"))
    )
    yield maya.pays_for("breakfast", dollars(60), on=saturday, split=meals).recorded_by(
        maya, at=instant("2026-12-12 09:00Z")
    )
    for person in (jo, leo):
        yield person.pays(maya, dollars(20), on=saturday, id=person.name).recorded_by(
            person, at=instant("2026-12-12 10:00Z")
        )
    yield expect(group.everyone_is_settled())


@step
def change(split: NamedSplit, start: CalendarDate) -> Steps:
    yield (
        split.definition("night-shifts")
        .starts_on(start, weights=two)
        .recorded_by(jo, at=instant("2026-12-12 17:00Z"))
    )
    yield expect(
        payment(jo.name).has_amount(dollars(20)),
        payment(leo.name).has_amount(dollars(20)),
    )


def dinner(split: ExpenseSplit) -> RecordedAction:
    return maya.pays_for("dinner", dollars(80), on=saturday, split=split).recorded_by(
        maya, at=instant("2026-12-12 18:00Z")
    )


def brunch(split: ExpenseSplit) -> RecordedAction:
    return maya.pays_for("brunch", dollars(40), on=sunday, split=split).recorded_by(
        maya, at=instant("2026-12-13 11:00Z")
    )


original_agreement_respected = expect(
    breakfast.has_shares({maya: dollars(20), jo: dollars(20), leo: dollars(20)}),
    leo.is_settled(),
    group.suggests(transfer(jo, maya, dollars(60))),
)


@scenario(id="meals.saturday_terms_reopen_breakfast", start=home)
def case_start_today() -> Steps:
    """Saturday's new Meals terms give Leo $20 back for the breakfast he ate."""
    yield from settled_breakfast()
    yield change(meals, saturday)
    yield expect(
        breakfast.has_shares({maya: dollars(30), jo: dollars(30)}),
        group.suggests(transfer(maya, leo, dollars(10)), transfer(jo, leo, dollars(10))),
    )
    yield dinner(meals)
    yield brunch(meals).focus_on(leo)
    yield expect(
        group.suggests(transfer(jo, maya, dollars(50)), transfer(jo, leo, dollars(20))),
        leo.can_collect(dollars(20)),
    )


@scenario(id="meals.tomorrow_alone_misses_dinner", start=home)
def case_start_tomorrow() -> Steps:
    """Starting the new terms tomorrow keeps breakfast settled but charges Leo for dinner."""
    yield from settled_breakfast()
    yield change(meals, sunday)
    yield expect(group.everyone_is_settled())
    yield dinner(meals)
    yield brunch(meals)
    yield expect(leo.owes(cents(2666)))


@scenario(id="meals.one_off_dinner", start=home)
def case_one_off_dinner() -> Steps:
    """A one-off dinner bridges the two agreements and leaves Leo settled."""
    yield from settled_breakfast()
    yield change(meals, sunday)
    yield dinner(two)
    yield brunch(meals).focus_on(leo)
    yield original_agreement_respected


@scenario(id="meals.separate_named_split_for_nights", start=home)
def case_new_name() -> Steps:
    """Using a different named split for dinner and brunch also keeps breakfast settled."""
    yield from settled_breakfast()
    yield change(night_shift, saturday)
    yield dinner(night_shift)
    yield brunch(night_shift)
    yield original_agreement_respected
