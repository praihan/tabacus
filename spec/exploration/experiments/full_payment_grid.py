"""Compare a settlement plan with the unpaid instructions after any full payment.

From spec, run python -m exploration.experiments.full_payment_grid grid 5 3.
This covers all labeled nonzero balances in ±$10, $20, ... up to $30, with
at least two senders and two recipients. Use "sample 8 30 --count 50" for
50 seeded draws of larger amounts. Each suggestion is tested independently
from the original ledger. The comparisons include sender, recipient and cents.
"""

import argparse

from exploration.experiments._balances import day, receipt, stamp, states
from tabacus_rules import MemberId, PaymentId, PositiveCents, RecordPayment, explore

from ._result import Result, show


def check(balances: tuple[int, ...]) -> tuple[int, int]:
    """Count full payments and those leaving both members with outstanding balances."""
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


def search(size: int, limit: int, sample: int | None = None) -> Result:
    groups = transfers = both_open = 0
    for balances in states(size, limit, sample):
        checked, internal = check(balances)
        groups += 1
        transfers += checked
        both_open += internal
    return Result(
        "full_payment_grid",
        {"members": size, "limit": limit, "sample": sample, "unit_cents": 1000},
        "transfers",
        {"groups": groups, "transfers": transfers, "both_endpoints_open": both_open, "changes": 0},
    )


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
    show(search(args.size, args.limit, args.count if args.mode == "sample" else None))


if __name__ == "__main__":
    main()
