"""A named split needs at least one participant, each with a positive whole-number weight."""

from casebook import Steps, circle, day, expect, group, instant, named_split, scenario
from scenarios.fixtures.maya_and_jo import jo, maya


@scenario(id="splits.participants_need_positive_shares", start=circle("Home", members=(maya, jo)))
def case_participants_need_positive_shares() -> Steps:
    """A named agreement needs at least one participant and a positive weight for each"""
    september_rent_terms = named_split("rent").definition("rent-september")

    yield expect(
        group.rejects(
            september_rent_terms.starts_on(day("2026-09-01"), weights={}).recorded_by(
                maya, at=instant("2026-09-01 16:00Z")
            ),
            because="A split needs at least one participant.",
        )
    )

    yield expect(
        group.rejects(
            september_rent_terms.starts_on(day("2026-09-01"), weights={jo: 0, maya: 2}).recorded_by(
                maya, at=instant("2026-09-01 16:01Z")
            ),
            because="A share weight must be a positive whole number.",
        )
    )

    yield expect(group.has_history())
