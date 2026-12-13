"""Test every way two cards can cover a $90 dinner shared by three diners.

From spec run python -m exploration.experiments.card_slips. Both diners
first entered the full amount. Leo has already sent each $30. Restore one
receipt with both real contributions. Check all positive cent allocations
and compare the result with recording each slip as a separate expense.
"""

from exploration.experiments.full_payment_grid import day, stamp
from tabacus_rules import (
    AddExpense,
    Circle,
    EditExpenseCharge,
    ExpenseId,
    MemberId,
    NonNegativeCents,
    PaymentId,
    PositiveCents,
    RecordPayment,
    ShareWeight,
    SplitWeights,
    explore,
)


def main() -> None:
    maya, jo, leo = map(MemberId, (1, 2, 3))
    circle = Circle.create("Bistro", {maya: "Maya", jo: "Jo", leo: "Leo"})
    first, second = ExpenseId("maya"), ExpenseId("jo")
    terms = SplitWeights({m: ShareWeight(1) for m in (maya, jo, leo)})
    for bill, payer in ((first, maya), (second, jo)):
        circle = circle.with_change(
            AddExpense(bill, day, NonNegativeCents(9000), payer, terms), by=payer, recorded_at=stamp
        )
    for recipient in (maya, jo):
        p = RecordPayment(PaymentId(str(recipient)), day, leo, recipient, PositiveCents(3000))
        circle = circle.with_change(p, by=leo, recorded_at=stamp)
    assert all(v == 0 for v in explore(circle).balances_cents.values())
    zero = circle.with_change(
        EditExpenseCharge(second, NonNegativeCents(0)), by=jo, recorded_at=stamp
    )
    changed = 0
    for a in range(1, 9000):
        contributions = {maya: NonNegativeCents(a), jo: NonNegativeCents(9000 - a)}
        kept = zero.with_change(
            EditExpenseCharge(first, NonNegativeCents(9000), contributions),
            by=maya,
            recorded_at=stamp,
        )
        actual = explore(kept).balances_cents
        assert actual == {maya: a - 6000, jo: 3000 - a, leo: 3000}
        slips = circle.with_change(
            EditExpenseCharge(first, contributions[maya]), by=maya, recorded_at=stamp
        )
        slips = slips.with_change(
            EditExpenseCharge(second, contributions[jo]), by=jo, recorded_at=stamp
        )
        separate = explore(slips).balances_cents
        if separate != actual:
            changed += 1
            assert a % 3 and separate == {
                maya: actual[maya] - 1,
                jo: actual[jo],
                leo: actual[leo] + 1,
            }
        else:
            assert a % 3 == 0
    print(
        "8999 positive card allocations; Leo can collect $30 in all. Separate slips changed one cent in",
        changed,
    )


if __name__ == "__main__":
    main()
