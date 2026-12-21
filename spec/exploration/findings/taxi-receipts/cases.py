"""Two fares on the same day have separate IDs, even when every other detail matches.

Related design

- [Charge corrections](../../../design/expenses.md#corrections)
- [Current balances](../../../design/balances.md#calculation)
"""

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
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)


@scenario(id="expenses.two_taxi_receipts", start=circle("Weekend", members=(maya, jo)))
def case_two_taxi_receipts() -> Steps:
    """Fixing one fare leaves Maya owing $5. Fixing the other leaves Jo owing $5.

    Each friend pays for one ride. Both enter the same $40 estimate.
    Jo checks the receipts on Sunday, starting with the ride home.
    """
    saturday = day("2026-10-10")
    halves = equal_shares(maya, jo)
    outward, home = expense("out"), expense("back")
    first = maya.pays_for(outward.id, dollars(40), on=saturday, split=halves).recorded_by(
        maya, at=instant("2026-10-10 11:00Z")
    )
    second = jo.pays_for(home.id, dollars(40), on=saturday, split=halves).recorded_by(
        jo, at=instant("2026-10-10 21:00Z")
    )
    yield first
    yield second
    yield expect(
        outward.has_contributions({maya: dollars(40)}),
        home.has_contributions({jo: dollars(40)}),
        group.everyone_is_settled(),
        group.suggests(),
    )

    ride_home = home.correct_charge(dollars(50)).recorded_by(jo, at=instant("2026-10-11 09:00Z"))
    yield ride_home
    corrected_home = (
        home.has_contributions({jo: dollars(50)}),
        home.has_shares({maya: dollars(25), jo: dollars(25)}),
    )
    yield expect(
        *corrected_home,
        outward.has_contributions({maya: dollars(40)}),
        outward.has_shares({maya: dollars(20), jo: dollars(20)}),
        maya.owes(dollars(5)),
        jo.can_collect(dollars(5)),
        group.suggests(transfer(maya, jo, dollars(5))),
    )

    ride_out = outward.correct_charge(dollars(60)).recorded_by(jo, at=instant("2026-10-11 09:01Z"))
    yield ride_out.focus_on(jo)
    yield expect(
        *corrected_home,
        outward.has_contributions({maya: dollars(60)}),
        outward.has_shares({maya: dollars(30), jo: dollars(30)}),
        group.has_history(first, second, ride_home, ride_out),
        group.has_payment_count(0),
        jo.owes(dollars(5)),
        maya.can_collect(dollars(5)),
        group.suggests(transfer(jo, maya, dollars(5))),
    )


@scenario(id="expenses.flat_fare_each_way", start=circle("Weekend", members=(maya, jo)))
def case_flat_fare_each_way() -> Steps:
    """Jo owes $20 after one $40 ride and $40 after two.

    Maya pays the same fare each way. Retrying the first entry,
    even with a mistaken $4 tip or Friday’s date, cannot add a second fare.
    """
    saturday = day("2026-10-10")
    entered = instant("2026-10-10 21:00Z")
    halves = equal_shares(maya, jo)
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
        group.suggests(transfer(jo, maya, dollars(20))),
    )
    duplicate = "Duplicate expense ID in this circle."
    yield first.expect_rejection(because=duplicate)
    yield one_ride
    yield (
        maya.pays_for(outward.id, dollars(44), on=saturday, split=halves)
        .recorded_by(maya, at=entered)
        .expect_rejection(because=duplicate)
    )
    yield one_ride
    yield (
        maya.pays_for(outward.id, dollars(40), on=day("2026-10-09"), split=halves)
        .recorded_by(maya, at=entered)
        .expect_rejection(because=duplicate)
    )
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
        group.suggests(transfer(jo, maya, dollars(40))),
    )
