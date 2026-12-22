"""Reaching the same balances by different edits restores the same suggested recipients.

Related design

- [Expense corrections](../../design/expenses.md#corrections)
- [Acceptance order for edits with the same timestamp](../../design/ledger.md#history)
- [Changing a named split](../../design/splits.md#changes)
- [Rounding](../../design/splits.md#rounding)
- [Settlement ties](../../design/settlement.md#ties)
- [Equal balances and recipients](../../design/settlement.md#recipients)
"""

from casebook import (
    Fixture,
    Steps,
    cents,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    expense,
    group,
    instant,
    member,
    named_split,
    scenario,
    suggested_payment,
)

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev = member("Cy", id=3), member("Dev", id=4)
saturday = day("2026-10-10")


@scenario(id="settlement.restored_pool_fee", start=circle("Swim club", members=(ana, bo, cy, dev)))
def case_restored_pool_fee() -> Steps:
    """Restoring the $100 price puts Ana and Bo back with their original recipients.

    Ana and Bo share the monthly pool fee. Cy and Dev advance $50
    each. Cy thinks his card was charged a penny less, then checks
    his receipt and restores the original amount. Both edits carry
    the same timestamp. The second edit takes effect last.
    """
    fees = named_split("pool")
    terms = fees.definition("season")
    fee = expense("october")
    agreement = terms.starts_on(saturday, weights=equal_weights(ana, bo)).recorded_by(
        ana, at=instant("2026-10-10 10:00Z")
    )
    yield agreement
    cards = {cy: dollars(50), dev: dollars(50)}
    charge = fee.costs(dollars(100), on=saturday, contributions=cards, split=fees).recorded_by(
        dev, at=instant("2026-10-10 10:05Z")
    )
    yield charge
    original = expect(
        fee.uses_definition(terms),
        fee.has_contributions(cards),
        fee.has_shares({ana: dollars(50), bo: dollars(50)}),
        group.suggests(
            suggested_payment(ana, cy, dollars(50)), suggested_payment(bo, dev, dollars(50))
        ),
    )
    yield original

    yield (
        fee.correct(cents(9_999))
        .recorded_by(dev, at=instant("2026-10-10 10:09Z"))
        .expect_rejection(because="Contributions total 10000 cents. The final cost is 9999 cents.")
    )
    yield expect(group.has_history(agreement, charge))
    yield original

    recorded = instant("2026-10-10 10:10Z")
    lower = {cy: cents(4_999), dev: dollars(50)}
    lower_charge = fee.correct(final_cost=cents(9_999), contributions=lower).recorded_by(
        cy, at=recorded
    )
    yield lower_charge
    yield expect(
        fee.uses_definition(terms),
        fee.has_contributions(lower),
        fee.has_shares({ana: dollars(50), bo: cents(4_999)}),
        group.suggests(
            suggested_payment(ana, dev, dollars(50)), suggested_payment(bo, cy, cents(4_999))
        ),
    )

    restore = fee.correct(final_cost=dollars(100), contributions=cards).recorded_by(cy, at=recorded)
    yield restore.focus_on(ana)
    yield original
    yield expect(
        group.has_history(agreement, charge, lower_charge, restore), group.has_payment_count(0)
    )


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
            "first-court", dollars(20), on=saturday, split=equal_weights(ana, dev)
        ).recorded_by(dev, at=instant("2026-10-10 10:00Z")),
    ),
)
morning_only = expect(
    ana.owes(dollars(10)), group.suggests(suggested_payment(ana, dev, dollars(10)))
)
fee = cy.pays_for(second.id, dollars(20), on=saturday, split=evening)
include_cy = terms.correct(weights=equal_weights(bo, cy))
earlier, later = instant("2026-10-10 18:00Z"), instant("2026-10-10 18:01Z")
both_courts = expect(
    second.uses_definition(terms),
    second.has_contributions({cy: dollars(20)}),
    second.has_shares({bo: dollars(10), cy: dollars(10)}),
    group.has_balances({ana: dollars(-10), bo: dollars(-10), cy: dollars(10), dev: dollars(10)}),
    group.has_payment_count(0),
    group.suggests(
        suggested_payment(ana, cy, dollars(10)), suggested_payment(bo, dev, dollars(10))
    ),
)


@scenario(id="settlement.court_bill_last", start=first_game)
def case_court_bill_last() -> Steps:
    """Entering Cy's bill changes Ana's $10 recipient from Dev to Cy."""
    yield morning_only
    yield include_cy.recorded_by(bo, at=earlier)
    yield morning_only
    yield fee.recorded_by(cy, at=later).focus_on(ana)
    yield both_courts


@scenario(id="settlement.court_split_last", start=first_game)
def case_court_split_last() -> Steps:
    """Adding Cy to the evening split changes Ana's $10 recipient from Dev to Cy."""
    yield morning_only
    yield fee.recorded_by(cy, at=earlier)
    yield expect(
        second.has_shares({bo: dollars(20)}),
        ana.owes(dollars(10)),
        bo.owes(dollars(20)),
        group.suggests(
            suggested_payment(ana, dev, dollars(10)), suggested_payment(bo, cy, dollars(20))
        ),
    )
    yield include_cy.recorded_by(bo, at=later).focus_on(ana)
    yield both_courts
