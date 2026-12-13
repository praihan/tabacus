"""Check whether the other sender's recipients change after a suggested payment.

Run from spec with python -m exploration.experiments.part_payments.
Use two debtors, two creditors, and amounts in $10 increments. These counts
describe a bounded grid, not how often members encounter a change in practice.
"""

from datetime import UTC, date, datetime
from itertools import product

from tabacus_rules import (
    AddExpense,
    CalendarDate,
    Circle,
    ExpenseId,
    Instant,
    MemberId,
    NonNegativeCents,
    PaymentId,
    PositiveCents,
    RecordPayment,
    ShareWeight,
    SplitWeights,
    explore,
)

ana, bo, cy, dev = map(MemberId, range(1, 5))
day = CalendarDate(date(2026, 10, 10))
stamp = Instant(datetime(2026, 10, 10, 12, tzinfo=UTC))


def _check() -> None:
    counts = {"partial": 0, "full": 0}
    changed = counts.copy()
    example = None
    for a, b, c in product(range(1, 9), repeat=3):
        d = a + b - c
        if not 1 <= d <= 8:
            continue
        group = Circle.create("Tickets", {ana: "Ana", bo: "Bo", cy: "Cy", dev: "Dev"})
        bill = AddExpense(
            ExpenseId("tickets"),
            day,
            NonNegativeCents(1000 * (a + b)),
            {cy: NonNegativeCents(1000 * c), dev: NonNegativeCents(1000 * d)},
            SplitWeights({ana: ShareWeight(a), bo: ShareWeight(b)}),
        )
        group = group.with_change(bill, by=cy, recorded_at=stamp)
        plan = explore(group).suggested_payments
        for item in plan:
            for amount in range(1000, item.amount_cents + 1, 1000):
                mode = "full" if amount == item.amount_cents else "partial"
                counts[mode] += 1
                payment = RecordPayment(
                    PaymentId("paid"), day, item.sender, item.recipient, PositiveCents(amount)
                )
                after = explore(group.with_change(payment, by=item.sender, recorded_at=stamp))
                before_peers = {p.recipient for p in plan if p.sender != item.sender}
                after_peers = {
                    p.recipient for p in after.suggested_payments if p.sender != item.sender
                }
                if before_peers != after_peers:
                    changed[mode] += 1
                    if example is None and before_peers.isdisjoint(after_peers):
                        example = ((a, b, c, d), plan, payment, after.suggested_payments)
    print("Transfers tried", counts)
    print("Other sender's recipients changed", changed)
    print("Example", example)


if __name__ == "__main__":
    _check()
