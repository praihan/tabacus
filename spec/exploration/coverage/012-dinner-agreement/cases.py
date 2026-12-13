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
    transfer,
)
from casebook.declaration.vocabulary import ExpenseSplit, NamedSplit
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
    yield expect(group).everyone_is_settled()


def change(split: NamedSplit, start: CalendarDate) -> Steps:
    yield (
        split.definition("night-shifts")
        .starts_on(start, weights=two)
        .recorded_by(jo, at=instant("2026-12-12 17:00Z"))
    )
    yield expect(payment(jo.name)).has_amount(dollars(20))
    yield expect(payment(leo.name)).has_amount(dollars(20))


def later_meals(dinner_split: ExpenseSplit, brunch_split: ExpenseSplit) -> Steps:
    yield maya.pays_for("dinner", dollars(80), on=saturday, split=dinner_split).recorded_by(
        maya, at=instant("2026-12-12 18:00Z")
    )
    yield maya.pays_for("brunch", dollars(40), on=sunday, split=brunch_split).recorded_by(
        maya, at=instant("2026-12-13 11:00Z")
    )


def original_agreement_respected() -> Steps:
    yield expect(breakfast).has_shares({maya: dollars(20), jo: dollars(20), leo: dollars(20)})
    yield expect(leo).is_settled()
    yield expect(group).suggests(transfer(jo, maya, dollars(60)))


@scenario(id="meals.saturday_terms_reopen_breakfast", start=home)
def case_start_today() -> Steps:
    """Saturday's new Meals terms give Leo $20 back for the breakfast he ate."""
    yield from settled_breakfast()
    yield from change(meals, saturday)
    yield expect(breakfast).has_shares({maya: dollars(30), jo: dollars(30)})
    yield expect(group).suggests(transfer(maya, leo, dollars(10)), transfer(jo, leo, dollars(10)))
    yield from later_meals(meals, meals)
    yield expect(group).suggests(transfer(jo, maya, dollars(50)), transfer(jo, leo, dollars(20)))


@scenario(id="meals.tomorrow_alone_misses_dinner", start=home)
def case_start_tomorrow() -> Steps:
    """Starting the new terms tomorrow keeps breakfast settled but charges Leo for dinner."""
    yield from settled_breakfast()
    yield from change(meals, sunday)
    yield expect(group).everyone_is_settled()
    yield from later_meals(meals, meals)
    yield expect(leo).owes(cents(2666))


@scenario(id="meals.one_off_dinner", start=home)
def case_one_off_dinner() -> Steps:
    """A one-off dinner bridges the two agreements and leaves Leo settled."""
    yield from settled_breakfast()
    yield from change(meals, sunday)
    yield from later_meals(two, meals)
    yield from original_agreement_respected()


@scenario(id="meals.separate_named_split_for_nights", start=home)
def case_new_name() -> Steps:
    """Using a different named split for dinner and brunch also keeps breakfast settled."""
    yield from settled_breakfast()
    yield from change(night_shift, saturday)
    yield from later_meals(night_shift, night_shift)
    yield from original_agreement_respected()
