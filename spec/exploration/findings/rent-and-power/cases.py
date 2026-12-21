"""Each household bill needs its own agreement in effect on the bill date."""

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


@scenario(id="home.power_needs_its_own_terms", start=circle("Home", members=(maya, jo)))
def case_power_needs_its_own_terms() -> Steps:
    """September's electricity bill needs Power terms even though Rent is available.

    Rent would charge Jo $100 and October's Power terms would charge
    her $150. Only the missing September Power terms give her $50.
    """
    lease_terms = rent_terms.starts_on(day("2026-09-01"), weights=halves).recorded_by(
        maya, at=instant("2026-09-01 09:00Z")
    )
    new_rate = power_terms.starts_on(october, weights={maya: 1, jo: 3}).recorded_by(
        jo, at=instant("2026-10-01 09:00Z")
    )
    yield lease_terms
    yield new_rate

    september = day("2026-09-30")
    reading = maya.pays_for(meter.id, dollars(200), on=september, split=power)
    yield (
        reading.recorded_by(maya, at=instant("2026-11-02 09:00Z"))
        .expect_rejection(
            because="Expense 'electricity' uses split 'power', which has no definition on or before 2026-09-30."
        )
        .focus_on(jo)
    )
    yield expect(
        group.has_history(lease_terms, new_rate), group.everyone_is_settled(), group.suggests()
    )

    old_terms = power.definition("september")
    yield old_terms.starts_on(september, weights={maya: 3, jo: 1}).recorded_by(
        jo, at=instant("2026-11-02 09:03Z")
    )
    yield reading.recorded_by(maya, at=instant("2026-11-02 09:04Z"))
    yield expect(
        meter.uses_definition(old_terms),
        meter.has_shares({maya: dollars(150), jo: dollars(50)}),
        jo.owes(dollars(50)),
        group.suggests(transfer(jo, maya, dollars(50))),
    )

    # The later start date still governs October even though September was entered last.
    next_bill = expense("october-electricity")
    yield maya.pays_for(next_bill.id, dollars(200), on=day("2026-10-31"), split=power).recorded_by(
        maya, at=instant("2026-11-02 09:05Z")
    )
    yield expect(
        next_bill.uses_definition(power_terms),
        next_bill.has_shares({maya: dollars(50), jo: dollars(150)}),
        jo.owes(dollars(200)),
        group.suggests(transfer(jo, maya, dollars(200))),
    )
