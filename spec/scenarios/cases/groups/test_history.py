from scenarios.casebook import Steps, cents, circle, expect, group, scenario
from scenarios.fixtures.maya_and_jo import jo, maya


@scenario(id="history.equal_recording_times", start=circle("Home", members=(maya, jo)))
def case_equal_recording_times() -> Steps:
    """Edits with the same timestamp appear in the order they were accepted"""
    accepted_at = "2026-11-03T18:15:00Z"
    first = jo.pays(maya, cents(20), on="2026-09-01", id="z").recorded_by(jo, at=accepted_at)
    yield first
    second = maya.pays(jo, cents(10), on="2026-09-01", id="a").recorded_by(maya, at=accepted_at)
    yield second

    yield expect(group).has_history(first, second)
