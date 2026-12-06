from scenarios.casebook import Steps, circle, expect, group, named_split, scenario
from scenarios.fixtures.maya_and_jo import jo, maya


@scenario(id="splits.participants_need_positive_shares", start=circle("Home", members=(maya, jo)))
def case_participants_need_positive_shares() -> Steps:
    """A named agreement needs at least one participant and a positive weight for each"""
    september_rent_terms = named_split("rent").definition("rent-september")

    yield expect(group).rejects(
        lambda: september_rent_terms.starts_on("2026-09-01", shares={}).recorded_by(
            maya, at="2026-09-01T16:00:00Z"
        ),
        because="A named split needs at least one participant.",
    )

    yield expect(group).rejects(
        lambda: september_rent_terms.starts_on("2026-09-01", shares={jo: 0, maya: 2}).recorded_by(
            maya, at="2026-09-01T16:01:00Z"
        ),
        because="A share weight must be a positive whole number.",
    )

    yield expect(group).has_history()
