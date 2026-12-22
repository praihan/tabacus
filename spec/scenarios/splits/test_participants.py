"""A named split needs at least one participant, each with a positive whole-number weight.

Related design

- [Participants and weights](../../design/splits.md#methods)
"""

from casebook import Steps, circle, day, expect, group, instant, named_split, scenario
from scenarios.fixtures.maya_and_jo import jo, maya


@scenario(id="splits.participants_need_positive_weights", start=circle("Home", members=(maya, jo)))
def case_participants_need_positive_weights() -> Steps:
    """A named agreement needs at least one participant and a positive weight for each"""
    september_rent_terms = named_split("rent").definition("rent-september")

    yield (
        september_rent_terms.starts_on(day("2026-09-01"), weights={})
        .recorded_by(maya, at=instant("2026-09-01 16:00Z"))
        .expect_rejection(because="A split needs at least one participant.")
    )

    yield (
        september_rent_terms.starts_on(day("2026-09-01"), weights={jo: 0, maya: 2})
        .recorded_by(maya, at=instant("2026-09-01 16:01Z"))
        .expect_rejection(because="A share weight must be a positive whole number.")
    )

    yield expect(group.has_empty_history())
