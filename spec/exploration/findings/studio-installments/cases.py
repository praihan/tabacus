"""Recalculating a bill must include every transfer, even money sent back.

Related design

- [Applied amounts](../../../design/payments.md#recording)
- [All four parts of a balance](../../../design/balances.md#calculation)
- [Charge corrections](../../../design/expenses.md#corrections)
- [Split corrections](../../../design/splits.md#changes)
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
    payment,
    scenario,
    transfer,
)

maya, jo = member("Maya", id=1), member("Jo", id=2)
october = day("2026-10-01")
room = named_split("room")
terms = room.definition("autumn")
rent = expense("studio")
booked = Fixture(
    id="studio.booked",
    title="Maya records $200 for October's studio. The musicians split it equally.",
    start=circle("Studio", members=(maya, jo)),
    steps=(
        terms.starts_on(october, weights=equal_shares(maya, jo)).recorded_by(
            maya, at=instant("2026-10-01 09:00Z")
        ),
        maya.pays_for(rent.id, dollars(200), on=october, split=room).recorded_by(
            maya, at=instant("2026-10-01 10:00Z")
        ),
    ),
)
rent_due = expect(jo.owes(dollars(100)), group.suggests(transfer(jo, maya, dollars(100))))


def two_payments() -> Steps:
    yield rent_due
    yield (
        jo.pays(maya, dollars(60), on=october, id="first")
        .recorded_by(jo, at=instant("2026-10-01 11:00Z"))
        .expect(jo.owes(dollars(40)), group.suggests(transfer(jo, maya, dollars(40))))
    )
    yield jo.pays(maya, dollars(40), on=day("2026-10-02"), id="rest").recorded_by(
        jo, at=instant("2026-10-02 12:00Z")
    )


def money_back() -> Steps:
    yield rent_due
    yield (
        jo.pays(maya, dollars(120), on=october, id="sent")
        .recorded_by(jo, at=instant("2026-10-01 11:00Z"))
        .expect(jo.can_collect(dollars(20)), group.suggests(transfer(maya, jo, dollars(20))))
    )
    yield maya.pays(jo, dollars(20), on=day("2026-10-02"), id="back").recorded_by(
        maya, at=instant("2026-10-02 12:00Z")
    )


installments = expect(
    group.has_payment_count(2),
    payment("first").has_amount(dollars(60)),
    payment("rest").has_amount(dollars(40)),
    group.has_payment_total(dollars(100), sender=jo, recipient=maya),
)
opposite = expect(
    group.has_payment_count(2),
    group.has_payment_total(dollars(120), sender=jo, recipient=maya),
    group.has_payment_total(dollars(20), sender=maya, recipient=jo),
)
before = expect(
    rent.uses_definition(terms),
    rent.has_contributions({maya: dollars(200)}),
    rent.has_shares({maya: dollars(100), jo: dollars(100)}),
    group.everyone_is_settled(),
    group.suggests(),
)
checked = instant("2026-10-03 09:00Z")
revised_share = (
    terms.correct_to(weights={maya: 3, jo: 2})
    .recorded_by(jo, at=checked)
    .focus_on(jo, note="Jo had agreed to two days in five.")
    .expect(
        rent.has_contributions({maya: dollars(200)}),
        rent.has_shares({maya: dollars(120), jo: dollars(80)}),
    )
)
revised_price = (
    rent.correct_charge(dollars(160))
    .recorded_by(jo, at=checked)
    .focus_on(jo, note="Maya paid $160. The $200 entry was a typo.")
    .expect(
        rent.has_contributions({maya: dollars(160)}),
        rent.has_shares({maya: dollars(80), jo: dollars(80)}),
    )
)
after = expect(
    rent.uses_definition(terms),
    maya.owes(dollars(20)),
    jo.can_collect(dollars(20)),
    group.suggests(transfer(maya, jo, dollars(20))),
)


@scenario(id="studio.share_after_installments", start=booked)
def case_share_after_installments() -> Steps:
    """Jo paid $60 and $40. Her two-fifths share leaves $20 to collect."""
    yield from two_payments()
    yield installments
    yield before
    yield revised_share
    yield installments
    yield after


@scenario(id="studio.price_after_installments", start=booked)
def case_price_after_installments() -> Steps:
    """Jo paid $60 and $40. Half the corrected price leaves $20 to collect."""
    yield from two_payments()
    yield installments
    yield before
    yield revised_price
    yield installments
    yield after


@scenario(id="studio.share_after_return", start=booked)
def case_share_after_return() -> Steps:
    """After returning $20, Maya owes Jo another $20 when they correct the split."""
    yield from money_back()
    yield opposite
    yield before
    yield revised_share
    yield opposite
    yield after


@scenario(id="studio.price_after_return", start=booked)
def case_price_after_return() -> Steps:
    """After returning $20, Maya owes Jo another $20 when they correct the price."""
    yield from money_back()
    yield opposite
    yield before
    yield revised_price
    yield opposite
    yield after
