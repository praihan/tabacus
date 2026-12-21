"""Compare explicit split choices. Casebook cannot exercise the entry form."""

from casebook import (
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
rent = named_split("rent")
october = rent.definition("october")
november = rent.definition("november")
bill = expense("october-rent")
halves = equal_shares(maya, jo)
oct1 = day("2026-10-01")
home = Fixture(
    id="flat.november",
    title="The first Rent terms on file start on November 1.",
    start=circle("Flat", members=(maya, jo)),
    steps=(
        november.starts_on(day("2026-11-01"), weights=halves).recorded_by(
            maya, at=instant("2026-11-01 09:00Z")
        ),
    ),
)
entry_time = instant("2026-11-02 09:00Z")
add_terms = october.starts_on(oct1, weights=halves).recorded_by(jo, at=entry_time)
one_off = maya.pays_for(bill.id, dollars(1000), on=oct1, split=halves).recorded_by(
    maya, at=entry_time
)
linked = maya.pays_for(bill.id, dollars(1000), on=oct1, split=rent).recorded_by(maya, at=entry_time)
paid = jo.pays(maya, dollars(450), on=day("2026-11-02"), id="part").recorded_by(
    jo, at=instant("2026-11-02 10:00Z")
)
correct = october.correct_to(weights={maya: 3, jo: 2}).recorded_by(
    jo, at=instant("2026-11-02 11:00Z")
)
initial = expect(
    bill.has_shares({maya: dollars(500), jo: dollars(500)}),
    jo.owes(dollars(50)),
    maya.can_collect(dollars(50)),
    group.suggests(transfer(jo, maya, dollars(50))),
)
receipt = expect(
    group.has_payment_count(1), group.has_payment_total(dollars(450), sender=jo, recipient=maya)
)


def change_october() -> Steps:
    """Show the common $50 debt and check that Jo's payment survives correction."""
    yield paid
    yield initial
    yield receipt
    yield correct.focus_on(jo)
    yield receipt


@scenario(id="flat.one_off_first", start=home)
def case_one_off_first() -> Steps:
    """Maya enters equal shares before Rent covers October. Jo still owes $50."""
    yield one_off
    yield add_terms
    yield from change_october()
    yield initial
    yield expect(group.has_history(*home.steps, one_off, add_terms, paid, correct))


@scenario(id="flat.rent_first", start=home)
def case_rent_first() -> Steps:
    """Rent already covers October. Maya uses it and Jo now has $50 to collect."""
    yield add_terms
    yield linked
    yield expect(bill.uses_definition(october))
    yield from change_october()
    yield expect(
        bill.uses_definition(october),
        bill.has_shares({maya: dollars(600), jo: dollars(400)}),
        maya.owes(dollars(50)),
        jo.can_collect(dollars(50)),
        group.suggests(transfer(maya, jo, dollars(50))),
        group.has_history(*home.steps, add_terms, linked, paid, correct),
    )


@scenario(id="flat.choose_one_off", start=home)
def case_choose_one_off() -> Steps:
    """Rent covers October. Maya still chooses one-off equal shares and Jo owes $50."""
    yield add_terms
    yield one_off
    yield from change_october()
    yield initial
    yield expect(group.has_history(*home.steps, add_terms, one_off, paid, correct))


@scenario(id="flat.correct_the_charge", start=home)
def case_correct_the_charge() -> Steps:
    """Correcting a $900 entry to $1,000 keeps its one-off halves, even with matching Rent terms."""
    mistaken = maya.pays_for(bill.id, dollars(900), on=oct1, split=halves).recorded_by(
        maya, at=entry_time
    )
    yield mistaken
    yield add_terms
    yield paid
    yield expect(
        bill.has_shares({maya: dollars(450), jo: dollars(450)}),
        group.everyone_is_settled(),
        group.suggests(),
    )

    price = bill.correct_charge(dollars(1000)).recorded_by(maya, at=instant("2026-11-02 10:30Z"))
    yield price
    yield expect(bill.has_contributions({maya: dollars(1000)}))
    yield initial

    yield correct.focus_on(jo)
    yield initial
    yield receipt
    yield expect(group.has_history(*home.steps, mistaken, add_terms, paid, price, correct))
