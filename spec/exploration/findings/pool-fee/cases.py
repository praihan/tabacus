"""Round the whole revised charge under the same agreement after each edit.

Related design

- [Expense corrections](../../../design/expenses.md#corrections)
- [Rounding](../../../design/splits.md#rounding)
- [Equal balances and recipients](../../../design/settlement.md#recipients)
"""

from casebook import (
    Steps,
    cents,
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

ana, bo = member("Ana", id=1), member("Bo", id=2)
cy, dev = member("Cy", id=3), member("Dev", id=4)


@scenario(
    id="expenses.round_the_revised_total", start=circle("Swim club", members=(ana, bo, cy, dev))
)
def case_round_the_revised_total() -> Steps:
    """Restoring the $100 price puts Ana and Bo back with their original recipients.

    Ana and Bo share the monthly pool fee. Cy and Dev advance $50
    each. Cy thinks his card was charged a penny less, then checks
    his receipt and restores the original amount.
    """
    fees = named_split("pool")
    terms = fees.definition("season")
    saturday = day("2026-10-10")
    fee = expense("october")
    agreement = terms.starts_on(saturday, weights=equal_shares(ana, bo)).recorded_by(
        ana, at=instant("2026-10-10 10:00Z")
    )
    yield agreement
    cards = {cy: dollars(50), dev: dollars(50)}
    charge = fee.charge(dollars(100), on=saturday, paid_by=cards, split=fees).recorded_by(
        dev, at=instant("2026-10-10 10:05Z")
    )
    yield charge
    original = expect(
        fee.uses_definition(terms),
        fee.has_contributions(cards),
        fee.has_shares({ana: dollars(50), bo: dollars(50)}),
        group.suggests(transfer(ana, cy, dollars(50)), transfer(bo, dev, dollars(50))),
    )
    yield original

    yield (
        fee.correct_charge(cents(9999))
        .recorded_by(dev, at=instant("2026-10-10 10:09Z"))
        .expect_rejection(
            because="Payer amounts total 10000 cents. The expense charge is 9999 cents."
        )
    )
    yield expect(group.has_history(agreement, charge))
    yield original

    lower = {cy: cents(4999), dev: dollars(50)}
    discount = fee.correct_charge(cents(9999), paid_by=lower).recorded_by(
        cy, at=instant("2026-10-10 10:10Z")
    )
    yield discount
    yield expect(
        fee.uses_definition(terms),
        fee.has_contributions(lower),
        fee.has_shares({ana: dollars(50), bo: cents(4999)}),
        group.suggests(transfer(ana, dev, dollars(50)), transfer(bo, cy, cents(4999))),
    )

    restore = fee.correct_charge(dollars(100), paid_by=cards).recorded_by(
        cy, at=instant("2026-10-10 10:12Z")
    )
    yield restore.focus_on(ana)
    yield original
    yield expect(
        group.has_history(agreement, charge, discount, restore), group.has_payment_count(0)
    )
