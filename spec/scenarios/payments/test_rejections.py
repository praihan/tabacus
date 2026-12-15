"""Payments require a positive amount and two distinct members. Rejected payments leave no edit."""

from casebook import Steps, cents, circle, day, dollars, expect, group, instant, scenario
from scenarios.fixtures.maya_and_jo import jo, maya

home = circle("Home", members=(maya, jo))


@scenario(id="payments.self_payment_rejected", start=home)
def case_self_payment() -> Steps:
    """Recording a payment to yourself is rejected"""
    yield expect(
        group.rejects(
            maya.pays(maya, dollars(1), on=day("2026-09-01"), id="self").recorded_by(
                maya, at=instant("2026-09-01 12:00Z")
            ),
            because="A payment needs two distinct members.",
        )
    )

    yield expect(group.has_history())


@scenario(id="payments.nonpositive_amount_rejected", start=home)
def case_nonpositive_payment() -> Steps:
    """Both zero and negative payments are rejected"""
    yield expect(
        group.rejects(
            jo.pays(maya, cents(0), on=day("2026-09-01"), id="zero").recorded_by(
                jo, at=instant("2026-09-01 12:00Z")
            ),
            because="A payment amount must be a positive number of whole cents.",
        )
    )

    yield expect(
        group.rejects(
            jo.pays(maya, cents(-1), on=day("2026-09-01"), id="negative").recorded_by(
                jo, at=instant("2026-09-01 12:01Z")
            ),
            because="A payment amount must be a positive number of whole cents.",
        )
    )

    yield expect(group.has_history())
