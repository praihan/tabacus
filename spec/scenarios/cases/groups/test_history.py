from scenarios.casebook import Scenario, expect, group
from scenarios.fixtures.household import home, jo, maya

accepted_at = "2026-11-03T18:15:00Z"
first = jo.pays(maya, 20, on="2026-09-01", id="z").recorded_by(jo, at=accepted_at)
second = maya.pays(jo, 10, on="2026-09-01", id="a").recorded_by(maya, at=accepted_at)

case_equal_recording_times = Scenario(
    id="history.equal_recording_times",
    title="Edits with the same timestamp appear in the order they were accepted",
    start=home,
    steps=(first, second, expect(group).has_history(first, second)),
)
