"""One effective day can start two independent household agreements."""

from casebook import (
    DatedDefinition,
    Fixture,
    Steps,
    circle,
    day,
    dollars,
    equal_shares,
    expect,
    expense,
    group,
    instant,
    member,
    named_split,
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
rent, power = named_split("rent"), named_split("power")
rent_terms = rent.definition("rent-autumn")
power_terms = power.definition("power-autumn")
lease, meter = expense("apartment"), expense("electricity")
october = day("2026-10-01")
halves = equal_shares(maya, jo)
home = Fixture(
    id="home.autumn",
    title="Rent and Power both start at 50/50 on October 1. Jo sends $450 toward both bills.",
    start=circle("Home", members=(maya, jo)),
    steps=(
        rent_terms.starts_on(october, weights=halves).recorded_by(
            maya, at=instant("2026-10-01 09:00Z")
        ),
        power_terms.starts_on(october, weights=halves).recorded_by(
            jo, at=instant("2026-10-01 10:00Z")
        ),
        maya.pays_for(lease.id, dollars(1_000), on=october, split=rent).recorded_by(
            maya, at=instant("2026-10-01 12:00Z")
        ),
        maya.pays_for(meter.id, dollars(200), on=october, split=power).recorded_by(
            maya, at=instant("2026-10-01 13:00Z")
        ),
        jo.pays(maya, dollars(450), on=october, id="toward-both").recorded_by(
            jo, at=instant("2026-10-01 17:00Z")
        ),
    ),
)
agreements = expect(
    lease.uses_definition(rent_terms),
    meter.uses_definition(power_terms),
    group.has_payment_count(1),
    group.has_payment_total(dollars(450), sender=jo, recipient=maya),
)
half_rent = lease.has_shares({maya: dollars(500), jo: dollars(500)})
half_power = meter.has_shares({maya: dollars(100), jo: dollars(100)})


def correct(terms: DatedDefinition) -> Steps:
    """Change Jo's share to a quarter on exactly one of the two agreements."""
    yield agreements
    yield expect(
        half_rent,
        half_power,
        jo.owes(dollars(150)),
        group.suggests(transfer(jo, maya, dollars(150))),
    )
    entry = terms.correct_to(weights={maya: 3, jo: 1}).recorded_by(
        jo, at=instant("2026-10-02 12:00Z")
    )
    yield entry.focus_on(jo)
    yield agreements
    yield expect(group.has_history(*home.steps, entry))


@scenario(id="home.correct_rent", start=home)
def case_rent() -> Steps:
    """Jo covers a quarter of the rent. Maya owes Jo $100."""
    yield from correct(rent_terms)
    yield expect(
        lease.has_shares({maya: dollars(750), jo: dollars(250)}),
        half_power,
        maya.owes(dollars(100)),
        jo.can_collect(dollars(100)),
        group.suggests(transfer(maya, jo, dollars(100))),
    )


@scenario(id="home.correct_power", start=home)
def case_power() -> Steps:
    """Jo covers a quarter of the power bill. Jo still owes Maya $100."""
    yield from correct(power_terms)
    yield expect(
        half_rent,
        meter.has_shares({maya: dollars(150), jo: dollars(50)}),
        jo.owes(dollars(100)),
        maya.can_collect(dollars(100)),
        group.suggests(transfer(jo, maya, dollars(100))),
    )
