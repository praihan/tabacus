"""Compare a settlement plan with the unpaid instructions after any full payment.

From spec, run python -m exploration.experiments.full_payment_grid grid 5 3.
This covers all labeled nonzero balances in ±$10, $20, ... up to $30, with
at least two senders and two recipients. Use "sample 8 30 --count 50" for
50 seeded draws of larger amounts. Each suggestion is tested independently
from the original ledger. The comparisons include sender, recipient and cents.
"""

import argparse
from collections.abc import Iterator, Sequence
from datetime import UTC, date, datetime
from itertools import product
from random import Random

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

day = CalendarDate(date(2026, 12, 12))
stamp = Instant(datetime(2026, 12, 12, 18, tzinfo=UTC))


def balanced(prefix: Sequence[int], limit: int) -> tuple[int, ...] | None:
    last = -sum(prefix)
    if last == 0 or abs(last) > limit:
        return None
    balances = (*prefix, last)
    if 2 <= sum(x < 0 for x in balances) <= len(balances) - 2:
        return balances
    return None


def states(size: int, limit: int, count: int | None) -> Iterator[tuple[int, ...]]:
    values = (*range(-limit, 0), *range(1, limit + 1))
    if count is None:
        for prefix in product(values, repeat=size - 1):
            if (balances := balanced(prefix, limit)) is not None:
                yield balances
        return

    rng = Random(20261213)
    for _ in range(count):
        while True:
            prefix = rng.choices(values, k=size - 1)
            if (balances := balanced(prefix, limit)) is not None:
                yield balances
                break


def receipt(balances: tuple[int, ...]) -> Circle:
    contributions = {}
    weights = {}
    names = {}
    for index, amount in enumerate(balances, 1):
        person = MemberId(index)
        names[person] = f"Member {index}"
        if amount > 0:
            contributions[person] = NonNegativeCents(1000 * amount)
        else:
            weights[person] = ShareWeight(-amount)
    charge = NonNegativeCents(sum(contributions.values()))
    bill = AddExpense(ExpenseId("tickets"), day, charge, contributions, SplitWeights(weights))
    return Circle.create("Tickets", names).with_change(bill, by=MemberId(1), recorded_at=stamp)


def check(balances: tuple[int, ...]) -> tuple[int, int]:
    ledger = receipt(balances)
    original = explore(ledger)
    assert tuple(
        original.balances_cents[MemberId(i)] for i in range(1, len(balances) + 1)
    ) == tuple(x * 1000 for x in balances)
    plan = original.suggested_payments
    internal = 0
    for index, paid in enumerate(plan):
        payment = RecordPayment(
            PaymentId("paid"), day, paid.sender, paid.recipient, PositiveCents(paid.amount_cents)
        )
        after = explore(ledger.with_change(payment, by=paid.sender, recorded_at=stamp))
        expected = plan[:index] + plan[index + 1 :]
        if after.suggested_payments != expected:
            raise AssertionError((balances, paid, expected, after.suggested_payments))
        if after.balances_cents[paid.sender] and after.balances_cents[paid.recipient]:
            internal += 1
    return len(plan), internal


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("grid", "sample"))
    parser.add_argument("size", type=int)
    parser.add_argument("limit", type=int)
    parser.add_argument("--count", type=int, default=50)
    args = parser.parse_args()
    if args.size < 4 or args.limit < 1 or args.count < 1:
        parser.error("Use at least four people and positive bounds.")
    if args.size % 2 and args.limit == 1:
        parser.error("An odd number of nonzero ±1 balances cannot sum to zero.")
    groups = transfers = both_open = 0
    count = args.count if args.mode == "sample" else None
    for balances in states(args.size, args.limit, count):
        checked, internal = check(balances)
        groups += 1
        transfers += checked
        both_open += internal
    print(
        f"{args.mode} members={args.size} limit={args.limit} groups={groups} "
        f"transfers={transfers} both_endpoints_open={both_open} changes=0",
        flush=True,
    )


if __name__ == "__main__":
    main()
