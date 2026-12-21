"""Charge by the agreed room areas before rounding anything to money.

Related design

- [Correcting an agreement](../../../design/splits.md#changes)
- [Whole-number weights](../../../design/splits.md#methods)
- [Payment amounts](../../../design/payments.md#amounts)
"""

from casebook import (
    Steps,
    circle,
    day,
    dollars,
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

maya, jo = member("Maya", id=1), member("Jo", id=2)


@scenario(id="expenses.room_areas", start=circle("Sublet", members=(maya, jo)))
def case_room_areas() -> Steps:
    """Jo advances $800. Her 125 square feet of the 300 cost $750."""

    yield jo.pays(maya, dollars(800), on=day("2026-09-30"), id="advance").recorded_by(
        jo, at=instant("2026-09-30 15:00Z")
    )
    yield expect(jo.can_collect(dollars(800)), maya.owes(dollars(800)))

    rent = expense("rent")
    yield (
        maya.pays_for(rent.id, dollars(1800), on=day("2026-10-01"), split={maya: 175, jo: 125})
        .recorded_by(maya, at=instant("2026-10-01 09:00Z"))
        .focus_on(jo)
    )
    yield expect(
        rent.has_shares({maya: dollars(1050), jo: dollars(750)}),
        payment("advance").has_amount(dollars(800)),
        jo.can_collect(dollars(50)),
        maya.owes(dollars(50)),
        group.suggests(transfer(maya, jo, dollars(50))),
    )


@scenario(id="splits.correct_room_sizes", start=circle("Sublet", members=(maya, jo)))
def case_correct_room_sizes() -> Steps:
    """Jo corrects the two room sizes. Her $250 debt becomes a $50 credit.

    The first entry gives Maya the smaller room. Jo puts her own name
    first when she corrects it. Both entries list 125 followed by 175.
    """
    rent = named_split("rent")
    lease = rent.definition("lease")
    october = day("2026-10-01")
    advance = jo.pays(maya, dollars(800), on=day("2026-09-30"), id="advance").recorded_by(
        jo, at=instant("2026-09-30 15:00Z")
    )
    yield advance
    terms = lease.starts_on(october, weights={maya: 125, jo: 175}).recorded_by(
        maya, at=instant("2026-10-01 08:55Z")
    )
    yield terms
    bill = expense("rent")
    charge = maya.pays_for(bill.id, dollars(1800), on=october, split=rent).recorded_by(
        maya, at=instant("2026-10-01 09:00Z")
    )
    yield charge
    yield expect(
        bill.has_shares({maya: dollars(750), jo: dollars(1050)}),
        jo.owes(dollars(250)),
        maya.can_collect(dollars(250)),
        group.suggests(transfer(jo, maya, dollars(250))),
    )

    correction = lease.correct_to({jo: 125, maya: 175}).recorded_by(
        jo, at=instant("2026-10-01 09:05Z")
    )
    yield correction.focus_on(jo)
    yield expect(
        group.has_history(advance, terms, charge, correction),
        group.has_payment_total(dollars(800), sender=jo, recipient=maya),
        bill.uses_definition(lease),
        bill.has_shares({maya: dollars(1050), jo: dollars(750)}),
        jo.can_collect(dollars(50)),
        maya.owes(dollars(50)),
        group.suggests(transfer(maya, jo, dollars(50))),
    )
