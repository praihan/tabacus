"""A later purchase uses the balance left after a partial payment or an overpayment.

Related design

- [Payments and debt](../../../design/payments.md#amounts)
- [Balance calculation](../../../design/balances.md#calculation)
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
    payment,
    scenario,
    transfer,
)

maya, jo, lee = member("Maya", id=1), member("Jo", id=2), member("Lee", id=3)
thursday = day("2026-10-01")
ticket = Fixture(
    id="concert.ticket",
    title="Maya buys Jo a $40 ticket.",
    start=circle("Friends", members=(maya, jo, lee)),
    steps=(
        maya.pays_for("ticket", dollars(40), on=thursday, split={jo: 1}).recorded_by(
            maya, at=instant("2026-10-01 09:00Z")
        ),
    ),
)
cash_time = instant("2026-10-01 12:00Z")
parking = lee.pays_for(
    "parking", dollars(30), on=day("2026-10-02"), split=equal_shares(maya, jo, lee)
).recorded_by(lee, at=instant("2026-10-02 13:00Z"))
parking_cost = (
    expense("parking").has_shares({maya: dollars(10), jo: dollars(10), lee: dollars(10)}),
    lee.can_collect(dollars(20)),
    group.has_payment_count(1),
)


@scenario(id="payments.credit_covers_parking", start=ticket)
def case_credit_covers_parking() -> Steps:
    """Jo sends $50 for a $40 ticket. Her credit covers Friday's parking."""
    yield jo.pays(maya, dollars(50), on=thursday, id="cash").recorded_by(jo, at=cash_time)
    yield expect(
        jo.can_collect(dollars(10)),
        maya.owes(dollars(10)),
        group.suggests(transfer(maya, jo, dollars(10))),
    )

    yield parking.focus_on(jo)
    yield expect(
        *parking_cost,
        payment("cash").has_amount(dollars(50)),
        jo.is_settled(),
        maya.owes(dollars(20)),
        group.suggests(transfer(maya, lee, dollars(20))),
    )


@scenario(id="payments.debt_carries_into_parking", start=ticket)
def case_debt_carries_into_parking() -> Steps:
    """Jo sends $30 for a $40 ticket. She owes Lee $20 after parking."""
    yield jo.pays(maya, dollars(30), on=thursday, id="cash").recorded_by(jo, at=cash_time)
    yield expect(
        jo.owes(dollars(10)),
        maya.can_collect(dollars(10)),
        group.suggests(transfer(jo, maya, dollars(10))),
    )

    yield parking.focus_on(jo)
    yield expect(
        *parking_cost,
        payment("cash").has_amount(dollars(30)),
        maya.is_settled(),
        jo.owes(dollars(20)),
        group.suggests(transfer(jo, lee, dollars(20))),
    )
