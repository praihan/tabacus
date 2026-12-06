from scenarios.casebook import Steps, cents, circle, dollars, expect, group, scenario
from scenarios.fixtures.maya_and_jo import jo, maya

home = circle("Home", members=(maya, jo))


@scenario(id="payments.self_payment_rejected", start=home)
def case_self_payment() -> Steps:
    """Recording a payment to yourself is rejected"""
    yield expect(group).rejects(
        lambda: maya.pays(maya, dollars(1), on="2026-09-01", id="self").recorded_by(
            maya, at="2026-09-01T12:00:00Z"
        ),
        because="A payment needs two distinct members.",
    )

    yield expect(group).has_history()


@scenario(id="payments.nonpositive_amount_rejected", start=home)
def case_nonpositive_payment() -> Steps:
    """Both zero and negative payments are rejected"""
    yield expect(group).rejects(
        lambda: jo.pays(maya, cents(0), on="2026-09-01", id="zero").recorded_by(
            jo, at="2026-09-01T12:00:00Z"
        ),
        because="A payment amount must be a positive number of whole cents.",
    )

    yield expect(group).rejects(
        lambda: jo.pays(maya, cents(-1), on="2026-09-01", id="negative").recorded_by(
            jo, at="2026-09-01T12:01:00Z"
        ),
        because="A payment amount must be a positive number of whole cents.",
    )

    yield expect(group).has_history()
