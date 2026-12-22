"""An expense keeps its ID when its charge or payers change.

Related design

- [Expense corrections](../../design/expenses.md#corrections)
- [Recording payments](../../design/payments.md#recording)
- [Payment IDs](../../design/payments.md#duplicates)
"""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    expense,
    group,
    instant,
    member,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya


@scenario(id="expenses.two_matching_fares", start=circle("Weekend", members=(maya, jo)))
def case_two_matching_fares() -> Steps:
    """Two $40 taxi estimates count separately. Correcting both leaves Jo owing $55.

    Maya paid both fares. She enters the same estimate for each ride.
    Jo checks the receipts the next day, starting with the ride home.
    """
    saturday = day("2026-10-10")
    entered = instant("2026-10-10 21:00Z")
    halves = equal_weights(maya, jo)
    outward, home = expense("out"), expense("back")
    first = maya.pays_for(outward.id, dollars(40), on=saturday, split=halves).recorded_by(
        maya, at=entered
    )
    yield first
    shares = {maya: dollars(20), jo: dollars(20)}
    one_ride = expect(
        group.has_history(first),
        outward.has_shares(shares),
        jo.owes(dollars(20)),
        group.suggests(suggested_payment(jo, maya, dollars(20))),
    )
    duplicate = "Duplicate expense ID in this circle."
    for retry in (
        first,
        maya.pays_for(outward.id, dollars(44), on=saturday, split=halves).recorded_by(
            maya, at=entered
        ),
        maya.pays_for(outward.id, dollars(40), on=day("2026-10-09"), split=halves).recorded_by(
            maya, at=entered
        ),
    ):
        yield retry.expect_rejection(because=duplicate)
        yield one_ride

    second = maya.pays_for(home.id, dollars(40), on=saturday, split=halves).recorded_by(
        maya, at=entered
    )
    yield second.focus_on(jo)
    yield expect(
        group.has_history(first, second),
        outward.has_shares(shares),
        home.has_shares(shares),
        jo.owes(dollars(40)),
        maya.can_collect(dollars(40)),
        group.suggests(suggested_payment(jo, maya, dollars(40))),
    )

    ride_home = home.correct(dollars(50)).recorded_by(jo, at=instant("2026-10-11 09:00Z"))
    yield ride_home
    corrected_home = (
        home.has_contributions({maya: dollars(50)}),
        home.has_shares({maya: dollars(25), jo: dollars(25)}),
    )
    yield expect(
        *corrected_home,
        outward.has_contributions({maya: dollars(40)}),
        outward.has_shares(shares),
        jo.owes(dollars(45)),
        maya.can_collect(dollars(45)),
        group.suggests(suggested_payment(jo, maya, dollars(45))),
    )

    ride_out = outward.correct(dollars(60)).recorded_by(jo, at=instant("2026-10-11 09:01Z"))
    yield ride_out
    yield expect(
        *corrected_home,
        outward.has_contributions({maya: dollars(60)}),
        outward.has_shares({maya: dollars(30), jo: dollars(30)}),
        group.has_history(first, second, ride_home, ride_out),
        group.has_payment_count(0),
        jo.owes(dollars(55)),
        maya.can_collect(dollars(55)),
        group.suggests(suggested_payment(jo, maya, dollars(55))),
    )


leo = member("Leo", id=3)


@scenario(
    id="expenses.retry_after_payer_correction", start=circle("Bistro", members=(maya, jo, leo))
)
def case_retry_after_payer_correction() -> Steps:
    """Retrying the original dinner entry leaves Maya owing Jo $20.

    Jo uses the receipt number for her payment too. After both friends
    reimburse Maya, Jo finds her own $20 card slip for the same meal.
    """
    meal = expense("dinner")
    friday = day("2026-12-11")
    even = equal_weights(maya, jo, leo)
    original = maya.pays_for(meal.id, dollars(90), on=friday, split=even)
    bill = original.recorded_by(maya, at=instant("2026-12-11 19:00Z"))
    yield bill
    yield expect(
        group.suggests(
            suggested_payment(jo, maya, dollars(30)), suggested_payment(leo, maya, dollars(30))
        )
    )

    paid_at = instant("2026-12-11 19:30Z")
    paid_jo = jo.pays(maya, dollars(30), on=friday, id=meal.id).recorded_by(jo, at=paid_at)
    paid_leo = leo.pays(maya, dollars(30), on=friday, id="leo").recorded_by(leo, at=paid_at)
    yield paid_jo
    yield paid_leo
    payments = (
        group.has_payment_count(2),
        group.has_payment_total(dollars(30), sender=jo, recipient=maya),
        group.has_payment_total(dollars(30), sender=leo, recipient=maya),
    )
    yield expect(*payments, group.everyone_is_settled(), group.suggests())

    cards = {maya: dollars(70), jo: dollars(20)}
    correction = meal.correct(final_cost=dollars(90), contributions=cards).recorded_by(
        jo, at=instant("2026-12-11 20:00Z")
    )
    yield correction
    corrected = expect(
        group.has_history(bill, paid_jo, paid_leo, correction),
        meal.has_contributions(cards),
        meal.has_shares({maya: dollars(30), jo: dollars(30), leo: dollars(30)}),
        *payments,
        jo.can_collect(dollars(20)),
        maya.owes(dollars(20)),
        leo.is_settled(),
        group.suggests(suggested_payment(maya, jo, dollars(20))),
    )
    yield corrected

    retry = original.recorded_by(maya, at=instant("2026-12-11 20:30Z"))
    yield retry.expect_rejection(because="Duplicate expense ID in this circle.").focus_on(jo)
    yield corrected
