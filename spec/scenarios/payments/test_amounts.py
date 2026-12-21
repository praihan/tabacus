"""A partial payment reduces the debt. Paying more than is owed gives the sender a credit.

Related design

- [Partial payments and overpayments](../../design/payments.md#amounts)
"""

from casebook import Steps, day, dollars, expect, group, instant, scenario, transfer
from scenarios.fixtures.maya_and_jo import jo, maya
from scenarios.fixtures.september_rent_60_40 import september_rent_due


@scenario(id="payments.partial_rent", start=september_rent_due)
def case_partial_payment() -> Steps:
    """Paying $250 toward $400 of rent leaves $150 due"""
    yield expect(jo.owes(dollars(400)))

    yield jo.pays(maya, dollars(250), on=day("2026-09-29"), id="part-rent").recorded_by(
        jo, at=instant("2026-09-29 17:00Z")
    )

    yield expect(
        jo.owes(dollars(150)),
        maya.can_collect(dollars(150)),
        group.suggests(transfer(jo, maya, dollars(150))),
    )


@scenario(id="payments.rent_overpayment", start=september_rent_due)
def case_overpayment() -> Steps:
    """Applying the full $420 to a $400 debt leaves Jo $20 to collect"""
    yield expect(jo.owes(dollars(400)))

    yield jo.pays(maya, dollars(420), on=day("2026-09-29"), id="rent-plus-credit").recorded_by(
        jo, at=instant("2026-09-29 17:00Z")
    )

    yield expect(
        jo.can_collect(dollars(20)),
        maya.owes(dollars(20)),
        group.suggests(transfer(maya, jo, dollars(20))),
    )

    yield maya.pays(jo, dollars(20), on=day("2026-10-01"), id="return-credit").recorded_by(
        maya, at=instant("2026-10-01 12:00Z")
    )
    yield expect(
        group.everyone_is_settled(),
        group.has_payment_count(2),
        group.has_payment_total(dollars(420), sender=jo, recipient=maya),
        group.has_payment_total(dollars(20), sender=maya, recipient=jo),
        group.suggests(),
    )
