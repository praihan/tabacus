"""Compare the busiest buyer and shopper across shortest plans for three of each.

From spec run python -m exploration.experiments.workload_receipts 18.
Check every positive allocation on each side for totals from $30 to $180
in $10 units. Rows are buyers and columns are shoppers. In any shortest
plan the transfer graph has no cycle. Successively removing a leaf shows
that each transfer in such a plan must also be in whole $10 units.
"""

import argparse
from collections.abc import Iterator
from itertools import product

from exploration.experiments.full_payment_grid import receipt
from exploration.experiments.return_routes import allocations
from tabacus_rules import explore


def rows(amount: int, available: tuple[int, ...]) -> Iterator[tuple[int, ...]]:
    first, second, third = available
    for a in range(max(0, amount - second - third), min(first, amount) + 1):
        for b in range(max(0, amount - a - third), min(second, amount - a) + 1):
            yield a, b, amount - a - b


def possible_workloads(
    buyers: tuple[int, ...], shoppers: tuple[int, ...]
) -> tuple[int, set[tuple[int, int]]]:
    shortest = 10
    workloads: set[tuple[int, int]] = set()
    for first in rows(buyers[0], shoppers):
        available = tuple(a - b for a, b in zip(shoppers, first, strict=True))
        for second in rows(buyers[1], available):
            third = tuple(a - b for a, b in zip(available, second, strict=True))
            table = (first, second, third)
            outgoing = [sum(amount > 0 for amount in row) for row in table]
            count = sum(outgoing)
            if count > shortest:
                continue
            if count < shortest:
                shortest = count
                workloads.clear()
            incoming = [sum(amount > 0 for amount in column) for column in zip(*table, strict=True)]
            workloads.add((max(outgoing), max(incoming)))
    return shortest, workloads


def inspect(total: int) -> None:
    groups = conflicts = improvements = 0
    for buyers, shoppers in product(allocations(total, 3), repeat=2):
        shortest, options = possible_workloads(buyers, shoppers)
        plan = explore(receipt(tuple(-amount for amount in buyers) + shoppers)).suggested_payments
        outgoing = max(sum(t.sender == i for t in plan) for i in (1, 2, 3))
        incoming = max(sum(t.recipient == i for t in plan) for i in (4, 5, 6))
        assert len(plan) == shortest and (outgoing, incoming) in options
        best_out = min(a for a, _ in options)
        best_in = min(b for _, b in options)
        conflicts += int((best_out, best_in) not in options)
        improvements += int(any(a < outgoing and b <= incoming for a, b in options))
        groups += 1
    print(
        total,
        groups,
        "incompatible minimum workloads",
        conflicts,
        "can reduce busiest sender without raising busiest recipient",
        improvements,
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("limit", type=int, help="Largest total in $10 units.")
    args = parser.parse_args()
    if args.limit < 3:
        parser.error("Each of three buyers and three shoppers needs at least one $10 unit.")
    for total in range(3, args.limit + 1):
        inspect(total)
