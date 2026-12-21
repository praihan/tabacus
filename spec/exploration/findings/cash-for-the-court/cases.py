"""A single sender supplies all the cash even when two friends owe the recipient.

Related design

- [Sender and applied amount](../../../design/payments.md#recording)
- [Member balances](../../../design/balances.md#calculation)
"""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    group,
    instant,
    member,
    scenario,
    transfer,
)

maya, jo, lee = member("Maya", id=1), member("Jo", id=2), member("Lee", id=3)


@scenario(id="payments.sixty_for_the_court", start=circle("Squash", members=(maya, jo, lee)))
def case_sixty_for_the_court() -> Steps:
    """Jo advances $20 beyond her own share. Lee still owes $40, now to two friends."""

    saturday = day("2026-10-03")
    yield maya.pays_for(
        "court", dollars(120), on=saturday, split=equal_shares(maya, jo, lee)
    ).recorded_by(maya, at=instant("2026-10-03 09:00Z"))
    yield expect(
        maya.can_collect(dollars(80)),
        jo.owes(dollars(40)),
        lee.owes(dollars(40)),
        group.suggests(transfer(jo, maya, dollars(40)), transfer(lee, maya, dollars(40))),
    )

    yield (
        jo.pays(maya, dollars(60), on=saturday, id="cash")
        .recorded_by(maya, at=instant("2026-10-03 11:00Z"))
        .focus_on(jo)
    )
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(dollars(60), sender=jo, recipient=maya),
        group.has_payment_count(0, sender=lee),
        maya.can_collect(dollars(20)),
        jo.can_collect(dollars(20)),
        lee.owes(dollars(40)),
        group.suggests(transfer(lee, maya, dollars(20)), transfer(lee, jo, dollars(20))),
    )
