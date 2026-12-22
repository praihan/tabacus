"""Bills with the same initial shares can follow different agreements.

Rent and Power have separate definitions even when they start on the same day.
A one-off bill keeps its own weights when a matching agreement arrives later.
Switching one bill to exact amounts leaves the others on the named split.

Related design

- [Named and one-off agreements](../../design/splits.md#agreements)
- [Entry identity](../../design/ledger.md#entry-identity)
- [Exact amounts](../../design/splits.md#methods)
- [Effective dates](../../design/splits.md#dates)
- [Correcting a definition](../../design/splits.md#changes)
- [Correcting a charge](../../design/expenses.md#corrections)
"""

from casebook import (
    DatedDefinition,
    Fixture,
    Steps,
    cents,
    circle,
    day,
    dollars,
    equal_weights,
    exact_shares,
    expect,
    expense,
    group,
    instant,
    named_split,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya

rent, power = named_split("rent"), named_split("power")
rent_terms = rent.definition("rent-autumn")
power_terms = power.definition("power-autumn")
lease, meter = expense("apartment"), expense("electricity")
october = day("2026-10-01")
halves = equal_weights(maya, jo)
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


def correct_one_agreement(terms: DatedDefinition) -> Steps:
    """Change Jo's share to a quarter on exactly one of the two agreements."""
    yield agreements
    yield expect(
        half_rent,
        half_power,
        jo.owes(dollars(150)),
        group.suggests(suggested_payment(jo, maya, dollars(150))),
    )
    entry = terms.correct(weights={maya: 3, jo: 1}).recorded_by(jo, at=instant("2026-10-02 12:00Z"))
    yield entry.focus_on(jo)
    yield agreements
    yield expect(group.has_history(*home.steps, entry))


@scenario(id="splits.correct_rent_only", start=home)
def case_correct_rent_only() -> Steps:
    """Jo covers a quarter of the rent. Maya owes Jo $100."""
    yield from correct_one_agreement(rent_terms)
    yield expect(
        lease.has_shares({maya: dollars(750), jo: dollars(250)}),
        half_power,
        maya.owes(dollars(100)),
        jo.can_collect(dollars(100)),
        group.suggests(suggested_payment(maya, jo, dollars(100))),
    )


@scenario(id="splits.correct_power_only", start=home)
def case_correct_power_only() -> Steps:
    """Jo covers a quarter of the power bill. Jo still owes Maya $100."""
    yield from correct_one_agreement(power_terms)
    yield expect(
        half_rent,
        meter.has_shares({maya: dollars(150), jo: dollars(50)}),
        jo.owes(dollars(100)),
        maya.can_collect(dollars(100)),
        group.suggests(suggested_payment(jo, maya, dollars(100))),
    )


@scenario(id="splits.definition_id_in_use", start=home)
def case_definition_id_in_use() -> Steps:
    """November's Power terms cannot reuse October's Rent definition ID, even after a correction."""
    november = day("2026-11-01")
    duplicate = power.definition(rent_terms.id).starts_on(november, weights=halves)
    reason = "Duplicate definition ID in this circle."
    yield duplicate.recorded_by(maya, at=instant("2026-10-02 10:00Z")).expect_rejection(
        because=reason
    )

    correction = rent_terms.correct(weights={maya: 3, jo: 1}).recorded_by(
        jo, at=instant("2026-10-02 11:00Z")
    )
    yield correction
    yield duplicate.recorded_by(maya, at=instant("2026-10-02 12:00Z")).expect_rejection(
        because=reason
    )

    renewal = (
        power.definition("power-november")
        .starts_on(november, weights=halves)
        .recorded_by(maya, at=instant("2026-10-02 12:01Z"))
    )
    yield renewal
    yield expect(
        group.has_history(*home.steps, correction, renewal),
        lease.uses_definition(rent_terms),
        lease.has_shares({maya: dollars(750), jo: dollars(250)}),
        meter.uses_definition(power_terms),
        half_power,
    )


@scenario(id="splits.power_needs_its_own_terms", start=circle("Home", members=(maya, jo)))
def case_power_needs_its_own_terms() -> Steps:
    """September's electricity bill needs Power terms even though Rent is available.

    Jo owes $50 under September's Power terms. Applying Rent would
    charge her $100 and applying October's Power terms would charge her $150.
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
        group.suggests(suggested_payment(jo, maya, dollars(50))),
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
        group.suggests(suggested_payment(jo, maya, dollars(200))),
    )


@scenario(id="splits.one_off_after_charge_correction", start=circle("Flat", members=(maya, jo)))
def case_one_off_after_charge_correction() -> Steps:
    """Jo still owes $50 after corrections to a one-off charge and matching Rent terms.

    Rent starts in November. Maya saves the October bill as a one-off
    before Jo adds October terms with the same 50/50 split. The later
    change to 60/40 reveals whether either edit linked the bill to Rent.
    """
    november = (
        rent.definition("november")
        .starts_on(day("2026-11-01"), weights=halves)
        .recorded_by(maya, at=instant("2026-11-01 09:00Z"))
    )
    yield november
    bill = expense("october-rent")
    entry_time = instant("2026-11-02 09:00Z")
    mistaken = maya.pays_for(bill.id, dollars(900), on=october, split=halves).recorded_by(
        maya, at=entry_time
    )
    yield mistaken
    terms = rent.definition("october")
    add_terms = terms.starts_on(october, weights=halves).recorded_by(jo, at=entry_time)
    yield add_terms
    paid = jo.pays(maya, dollars(450), on=day("2026-11-02"), id="part").recorded_by(
        jo, at=instant("2026-11-02 10:00Z")
    )
    yield paid
    yield expect(
        bill.has_shares({maya: dollars(450), jo: dollars(450)}),
        group.everyone_is_settled(),
        group.suggests(),
    )

    price = bill.correct(dollars(1_000)).recorded_by(maya, at=instant("2026-11-02 10:30Z"))
    yield price
    yield expect(bill.has_contributions({maya: dollars(1_000)}))
    equal_rent = expect(
        bill.has_shares({maya: dollars(500), jo: dollars(500)}),
        jo.owes(dollars(50)),
        maya.can_collect(dollars(50)),
        group.suggests(suggested_payment(jo, maya, dollars(50))),
    )
    yield equal_rent

    correction = terms.correct(weights={maya: 3, jo: 2}).recorded_by(
        jo, at=instant("2026-11-02 11:00Z")
    )
    yield correction.focus_on(jo)
    yield equal_rent
    yield expect(
        group.has_payment_count(1),
        group.has_payment_total(dollars(450), sender=jo, recipient=maya),
        group.has_history(november, mistaken, add_terms, paid, price, correction),
    )


@scenario(id="splits.one_off_breakfast", start=circle("Weekend", members=(maya, jo)))
def case_one_off_breakfast() -> Steps:
    """Jo keeps a zero share of breakfast when the group corrects Meals.

    Maya pays for both meals and decides to cover breakfast herself.
    Only lunch follows the later correction to their shared agreement.
    """
    saturday = day("2026-11-14")
    meals = named_split("meals")
    terms = meals.definition("weekend")
    breakfast = expense("breakfast")
    lunch = expense("lunch")
    yield terms.starts_on(saturday, weights=halves).recorded_by(
        maya, at=instant("2026-11-14 07:00Z")
    )
    yield maya.pays_for(breakfast.id, dollars(20), on=saturday, split=meals).recorded_by(
        maya, at=instant("2026-11-14 08:00Z")
    )
    yield maya.pays_for(lunch.id, dollars(30), on=saturday, split=meals).recorded_by(
        maya, at=instant("2026-11-14 12:00Z")
    )
    yield expect(
        breakfast.uses_definition(terms), lunch.uses_definition(terms), jo.owes(dollars(25))
    )

    fixed = {maya: dollars(20), jo: cents(0)}
    yield (
        breakfast.correct(final_cost=dollars(20), split=exact_shares(fixed))
        .recorded_by(maya, at=instant("2026-11-14 13:00Z"))
        .focus_on(jo)
    )
    yield expect(
        breakfast.has_shares(fixed),
        lunch.has_shares({maya: dollars(15), jo: dollars(15)}),
        jo.owes(dollars(15)),
    )

    yield terms.correct(weights={maya: 2, jo: 1}).recorded_by(jo, at=instant("2026-11-14 14:00Z"))
    yield expect(
        breakfast.has_shares(fixed),
        lunch.uses_definition(terms),
        lunch.has_shares({maya: dollars(20), jo: dollars(10)}),
        jo.owes(dollars(10)),
        group.suggests(suggested_payment(jo, maya, dollars(10))),
    )
