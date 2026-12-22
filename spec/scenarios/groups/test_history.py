"""Edits appear in acceptance order, even when their recording instants are identical.

Related design

- [Edit history](../../design/ledger.md#history)
"""

from casebook import Steps, cents, circle, day, expect, group, instant, scenario, suggested_payment
from scenarios.fixtures.maya_and_jo import jo, maya


@scenario(id="history.equal_recording_times", start=circle("Home", members=(maya, jo)))
def case_equal_recording_times() -> Steps:
    """Edits with the same timestamp appear in the order they were accepted"""
    accepted_at = instant("2026-11-03 18:15Z")
    first = jo.pays(maya, cents(20), on=day("2026-09-01"), id="z").recorded_by(jo, at=accepted_at)
    yield first
    second = maya.pays(jo, cents(10), on=day("2026-09-01"), id="a").recorded_by(
        maya, at=accepted_at
    )
    yield second

    yield expect(
        group.has_history(first, second),
        maya.owes(cents(10)),
        jo.can_collect(cents(10)),
        group.suggests(suggested_payment(maya, jo, cents(10))),
    )
