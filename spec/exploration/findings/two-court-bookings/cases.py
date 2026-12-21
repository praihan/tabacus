"""Two badminton bookings lead to the same settlement, whichever edit comes last.

Related design

- [How to compare equal-length plans](../../../design/settlement.md#ties)
- [Earlier recipients](../../../design/settlement.md#recipients)
- [Changes to named agreements](../../../design/splits.md#changes)
"""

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

ana, bo, cy, dev = (member(n, id=i) for i, n in enumerate(("Ana", "Bo", "Cy", "Dev"), 1))
saturday = day("2026-10-10")
evening = named_split("evening")
terms = evening.definition("season")
second = expense("second-court")
first_game = Fixture(
    id="courts.morning",
    title="Dev pays for the morning court. Cy is missing from the evening split.",
    start=circle("Badminton", members=(ana, bo, cy, dev)),
    steps=(
        terms.starts_on(saturday, weights={bo: 1}).recorded_by(bo, at=instant("2026-10-10 09:00Z")),
        dev.pays_for(
            "first-court", dollars(20), on=saturday, split=equal_shares(ana, dev)
        ).recorded_by(dev, at=instant("2026-10-10 10:00Z")),
    ),
)
morning_only = expect(ana.owes(dollars(10)), group.suggests(transfer(ana, dev, dollars(10))))
fee = cy.pays_for(second.id, dollars(20), on=saturday, split=evening)
include_cy = terms.correct_to(weights=equal_shares(bo, cy))
earlier, later = instant("2026-10-10 18:00Z"), instant("2026-10-10 18:01Z")
both_courts = expect(
    second.uses_definition(terms),
    second.has_contributions({cy: dollars(20)}),
    second.has_shares({bo: dollars(10), cy: dollars(10)}),
    group.has_balances({ana: dollars(-10), bo: dollars(-10), cy: dollars(10), dev: dollars(10)}),
    group.has_payment_count(0),
    group.suggests(transfer(ana, cy, dollars(10)), transfer(bo, dev, dollars(10))),
)


@scenario(id="courts.bill_last", start=first_game)
def case_bill_last() -> Steps:
    """Entering Cy's bill changes Ana's $10 recipient from Dev to Cy."""
    yield morning_only
    yield include_cy.recorded_by(bo, at=earlier)
    yield morning_only
    yield fee.recorded_by(cy, at=later).focus_on(ana)
    yield both_courts


@scenario(id="courts.agreement_last", start=first_game)
def case_agreement_last() -> Steps:
    """Adding Cy to the evening split changes Ana's $10 recipient from Dev to Cy."""
    yield morning_only
    yield fee.recorded_by(cy, at=earlier)
    yield expect(
        second.has_shares({bo: dollars(20)}),
        ana.owes(dollars(10)),
        bo.owes(dollars(20)),
        group.suggests(transfer(ana, dev, dollars(10)), transfer(bo, cy, dollars(20))),
    )
    yield include_cy.recorded_by(bo, at=later).focus_on(ana)
    yield both_courts
