"""Money already sent for lunch counts even when a later bill reverses the plan.

Related design

- [Recording payments](../../../design/payments.md#recording)
- [Current balances](../../../design/balances.md#calculation)
- [Late expenses](../../../design/settlement.md#late-expenses-and-corrections)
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

maya, jo, lee = member("Maya", id=1), member("Jo", id=2), member("Lee", id=3)
weekend = circle("Weekend", members=(maya, jo, lee))
friday = day("2026-10-09")
rooms = expense("rental")
lunch = maya.pays_for(
    "lunch", dollars(90), on=friday, split=equal_shares(maya, jo, lee)
).recorded_by(maya, at=instant("2026-10-09 12:30Z"))
from_jo = jo.pays(maya, dollars(30), on=friday, id="jo").recorded_by(
    maya, at=instant("2026-10-09 20:00Z")
)
from_lee = lee.pays(maya, dollars(30), on=friday, id="lee").recorded_by(
    maya, at=instant("2026-10-09 20:01Z")
)
two_payments = (
    group.has_payment_count(2),
    group.has_payment_total(dollars(60)),
    group.has_payment_total(dollars(30), sender=jo, recipient=maya),
    group.has_payment_total(dollars(30), sender=lee, recipient=maya),
)


def check_in(*, lee_nights: int) -> Steps:
    """Both friends pay for lunch before check-in. Maya enters those payments at night."""
    yield lunch
    yield expect(group.suggests(transfer(jo, maya, dollars(30)), transfer(lee, maya, dollars(30))))
    yield rooms.charge(
        dollars(240),
        on=friday,
        paid_by={jo: dollars(110), lee: dollars(130)},
        split={maya: 1, jo: 1, lee: lee_nights},
    ).recorded_by(lee, at=instant("2026-10-09 16:00Z"))
    yield expect(group.has_payment_count(0))


@scenario(id="payments.lunch_after_check_in", start=weekend)
def case_lunch_after_check_in() -> Steps:
    """Jo is settled when Maya records the first $30. Lee can collect when she records the second."""
    yield from check_in(lee_nights=1)
    yield expect(
        rooms.has_shares({maya: dollars(80), jo: dollars(80), lee: dollars(80)}),
        jo.is_settled(),
        maya.owes(dollars(20)),
        lee.can_collect(dollars(20)),
        group.suggests(transfer(maya, lee, dollars(20))),
    )
    yield from_jo.focus_on(jo)
    yield expect(
        group.has_payment_total(dollars(30), sender=jo, recipient=maya),
        maya.owes(dollars(50)),
        jo.can_collect(dollars(30)),
        lee.can_collect(dollars(20)),
        group.suggests(transfer(maya, jo, dollars(30)), transfer(maya, lee, dollars(20))),
    )
    yield from_lee
    yield expect(
        *two_payments,
        maya.owes(dollars(80)),
        jo.can_collect(dollars(30)),
        lee.can_collect(dollars(50)),
        group.suggests(transfer(maya, jo, dollars(30)), transfer(maya, lee, dollars(50))),
    )


@scenario(id="payments.lee_stays_longer", start=weekend)
def case_lee_stays_longer() -> Steps:
    """Maya is settled when she records Jo's $30. She and Lee both owe when she records Lee's."""
    yield from check_in(lee_nights=2)
    yield expect(
        rooms.has_shares({maya: dollars(60), jo: dollars(60), lee: dollars(120)}),
        maya.is_settled(),
        jo.can_collect(dollars(20)),
        lee.owes(dollars(20)),
        group.suggests(transfer(lee, jo, dollars(20))),
    )
    yield from_jo.focus_on(maya)
    yield expect(
        group.has_payment_total(dollars(30), sender=jo, recipient=maya),
        maya.owes(dollars(30)),
        jo.can_collect(dollars(50)),
        lee.owes(dollars(20)),
        group.suggests(transfer(maya, jo, dollars(30)), transfer(lee, jo, dollars(20))),
    )
    yield from_lee
    yield expect(
        *two_payments,
        maya.owes(dollars(60)),
        jo.can_collect(dollars(50)),
        lee.can_collect(dollars(10)),
        group.suggests(transfer(maya, jo, dollars(50)), transfer(maya, lee, dollars(10))),
    )
