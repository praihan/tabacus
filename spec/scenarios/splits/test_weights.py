"""Maya and Jo split rent in proportion to their room sizes in square feet.

Both weights exceed 100. Each stays with its member even if the order of names changes.

Related design

- [Whole-number weights](../../design/splits.md#methods)
- [Rounding proportional shares](../../design/splits.md#rounding)
- [Correcting an agreement](../../design/splits.md#changes)
- [Payment amounts](../../design/payments.md#amounts)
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
    named_split,
    payment,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya

sublet = circle("Sublet", members=(maya, jo))
october = day("2026-10-01")
bill = expense("rent")
advance = jo.pays(maya, dollars(800), on=day("2026-09-30"), id="advance").recorded_by(
    jo, at=instant("2026-09-30 15:00Z")
)
by_area = bill.has_shares({maya: dollars(1_050), jo: dollars(750)})


@scenario(id="splits.one_off_room_sizes", start=sublet)
def case_one_off_room_sizes() -> Steps:
    """Jo advances $800. Her 125 square feet out of 300 cost $750."""
    yield advance
    yield expect(jo.can_collect(dollars(800)), maya.owes(dollars(800)))

    yield (
        maya.pays_for(bill.id, dollars(1_800), on=october, split={maya: 175, jo: 125})
        .recorded_by(maya, at=instant("2026-10-01 09:00Z"))
        .focus_on(jo)
    )
    yield expect(
        by_area,
        payment("advance").has_applied_amount(dollars(800)),
        jo.can_collect(dollars(50)),
        maya.owes(dollars(50)),
        group.suggests(suggested_payment(maya, jo, dollars(50))),
    )


@scenario(id="splits.correct_room_sizes", start=sublet)
def case_correct_room_sizes() -> Steps:
    """Jo corrects the two room sizes. Her $250 debt becomes a $50 credit.

    The first entry gives Maya the smaller room. Jo puts her own name
    first when she corrects it. Both entries list 125 followed by 175.
    """
    rent = named_split("rent")
    lease = rent.definition("lease")
    yield advance
    terms = lease.starts_on(october, weights={maya: 125, jo: 175}).recorded_by(
        maya, at=instant("2026-10-01 08:55Z")
    )
    yield terms
    charge = maya.pays_for(bill.id, dollars(1_800), on=october, split=rent).recorded_by(
        maya, at=instant("2026-10-01 09:00Z")
    )
    yield charge
    yield expect(
        bill.has_shares({maya: dollars(750), jo: dollars(1_050)}),
        jo.owes(dollars(250)),
        maya.can_collect(dollars(250)),
        group.suggests(suggested_payment(jo, maya, dollars(250))),
    )

    correction = lease.correct(weights={jo: 125, maya: 175}).recorded_by(
        jo, at=instant("2026-10-01 09:05Z")
    )
    yield correction.focus_on(jo)
    yield expect(
        group.has_history(advance, terms, charge, correction),
        group.has_payment_total(dollars(800), sender=jo, recipient=maya),
        bill.uses_definition(lease),
        by_area,
        jo.can_collect(dollars(50)),
        maya.owes(dollars(50)),
        group.suggests(suggested_payment(maya, jo, dollars(50))),
    )
