"""Correcting an expense or split preserves every recorded payment, including money sent back.

Related design

- [Applied amounts](../../design/payments.md#recording)
- [All four parts of a balance](../../design/balances.md#calculation)
- [Expense corrections](../../design/expenses.md#corrections)
- [Split corrections](../../design/splits.md#changes)
"""

from casebook import (
    Fixture,
    Steps,
    circle,
    day,
    dollars,
    equal_weights,
    expect,
    expense,
    group,
    instant,
    named_split,
    payment,
    scenario,
    suggested_payment,
)
from scenarios.fixtures.maya_and_jo import jo, maya

october = day("2026-10-01")
room = named_split("room")
terms = room.definition("autumn")
rent = expense("studio")
booked = Fixture(
    id="studio.booked",
    title="Maya records $200 for October's studio. The musicians split it equally.",
    start=circle("Studio", members=(maya, jo)),
    steps=(
        terms.starts_on(october, weights=equal_weights(maya, jo)).recorded_by(
            maya, at=instant("2026-10-01 09:00Z")
        ),
        maya.pays_for(rent.id, dollars(200), on=october, split=room).recorded_by(
            maya, at=instant("2026-10-01 10:00Z")
        ),
    ),
)

payments = expect(
    group.has_payment_count(3),
    payment("deposit").has_applied_amount(dollars(70)),
    payment("second").has_applied_amount(dollars(50)),
    group.has_payment_total(dollars(120), sender=jo, recipient=maya),
    group.has_payment_total(dollars(20), sender=maya, recipient=jo),
)
checked = instant("2026-10-03 09:00Z")
corrected = expect(
    rent.uses_definition(terms),
    maya.owes(dollars(20)),
    jo.can_collect(dollars(20)),
    group.suggests(suggested_payment(maya, jo, dollars(20))),
)


def paid_in_full() -> Steps:
    """Jo pays a $70 deposit and another $50. Maya sends the $20 excess back."""
    yield expect(jo.owes(dollars(100)), group.suggests(suggested_payment(jo, maya, dollars(100))))
    yield jo.pays(maya, dollars(70), on=october, id="deposit").recorded_by(
        jo, at=instant("2026-10-01 11:00Z")
    )
    yield expect(jo.owes(dollars(30)), group.suggests(suggested_payment(jo, maya, dollars(30))))
    yield jo.pays(maya, dollars(50), on=day("2026-10-02"), id="second").recorded_by(
        jo, at=instant("2026-10-02 12:00Z")
    )
    yield expect(
        jo.can_collect(dollars(20)), group.suggests(suggested_payment(maya, jo, dollars(20)))
    )
    yield maya.pays(jo, dollars(20), on=day("2026-10-02"), id="back").recorded_by(
        maya, at=instant("2026-10-02 12:30Z")
    )
    yield payments
    yield expect(
        rent.uses_definition(terms),
        rent.has_contributions({maya: dollars(200)}),
        rent.has_shares({maya: dollars(100), jo: dollars(100)}),
        group.everyone_is_settled(),
        group.suggests(),
    )


@scenario(id="payments.split_after_installments", start=booked)
def case_split_after_installments() -> Steps:
    """After returning $20, Maya owes Jo another $20 when they correct the split."""
    yield from paid_in_full()
    yield (
        terms.correct(weights={maya: 3, jo: 2})
        .recorded_by(jo, at=checked)
        .focus_on(jo, note="Jo had agreed to two days in five.")
        .expect(
            rent.has_contributions({maya: dollars(200)}),
            rent.has_shares({maya: dollars(120), jo: dollars(80)}),
        )
    )
    yield payments
    yield corrected


@scenario(id="payments.charge_after_installments", start=booked)
def case_charge_after_installments() -> Steps:
    """After returning $20, Maya owes Jo another $20 when they correct the price."""
    yield from paid_in_full()
    yield (
        rent.correct(dollars(160))
        .recorded_by(jo, at=checked)
        .focus_on(jo, note="Maya paid $160. The $200 entry was a typo.")
        .expect(
            rent.has_contributions({maya: dollars(160)}),
            rent.has_shares({maya: dollars(80), jo: dollars(80)}),
        )
    )
    yield payments
    yield corrected
