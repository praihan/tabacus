"""Cross-check limited-workload plans by independently enumerating payment tables.

From spec run python -m exploration.experiments.workload_tables 3 4 15.
For all sorted positive row and column totals at that total (in $10 units),
enumerate every nonnegative integer payment table. For each (max sends,
max receipts), keep the shortest count witnessed. Compare with the leaf
search for the original minimum and the cost of obtaining both marginal
workload minima together. A forest's leaf forces an entire remaining
balance, so whole-unit tables include at least one solution to each
feasible set of upper bounds on transfers and workloads.
"""

import argparse
from collections import Counter
from collections.abc import Iterator
from itertools import product

from exploration.experiments.full_payment_grid import receipt
from exploration.experiments.workload_limits import allowed, objectives, partitions
from tabacus_rules import explore


def rows(total: int, available: tuple[int, ...]) -> Iterator[tuple[int, ...]]:
    if len(available) == 1:
        if total <= available[0]:
            yield (total,)
        return
    tail = available[1:]
    for amount in range(max(0, total - sum(tail)), min(total, available[0]) + 1):
        for rest in rows(total - amount, tail):
            yield amount, *rest


def outcomes(buyers: tuple[int, ...], shoppers: tuple[int, ...]) -> dict[tuple[int, int], int]:
    best: dict[tuple[int, int], int] = {}

    def walk(
        index: int, credits: tuple[int, ...], receives: tuple[int, ...], count: int, sends: int
    ) -> None:
        if index == len(buyers):
            assert not any(credits)
            key = sends, max(receives)
            best[key] = min(count, best.get(key, count))
            return
        for row in rows(buyers[index], credits):
            degree = sum(amount > 0 for amount in row)
            remaining = tuple(a - b for a, b in zip(credits, row, strict=True))
            received = tuple(n + int(x > 0) for n, x in zip(receives, row, strict=True))
            walk(index + 1, remaining, received, count + degree, max(sends, degree))

    walk(0, shoppers, (0,) * len(shoppers), 0, 0)
    return best


def inspect(n: int, m: int, total: int, compare_simulator: bool = False) -> None:
    checked = 0
    first = None
    for buy, shop in product(partitions(total, n), partitions(total, m)):
        table = outcomes(buy, shop)
        shortest = min(table.values())
        admissible = [(a, b) for (a, b), length in table.items() if length == shortest]
        if compare_simulator:
            plan = explore(receipt(tuple(-amount for amount in buy) + shop)).suggested_payments
            out = Counter(leg.sender for leg in plan)
            inc = Counter(leg.recipient for leg in plan)
            assert len(plan) == shortest and (max(out.values()), max(inc.values())) in admissible
        send = min(a for a, _ in admissible)
        receive = min(b for _, b in admissible)
        joint = (send, receive) in admissible
        assert objectives(buy, shop) == (shortest, send, receive, joint), (buy, shop, table)
        upper = n + m - 1
        more = min((v for (a, b), v in table.items() if a <= send and b <= receive), default=None)
        if more is not None:
            assert allowed(buy, shop, more, send, receive)
            assert not allowed(buy, shop, more - 1, send, receive)
        else:
            assert not allowed(buy, shop, upper, send, receive)
        if not joint and first is None:
            first = buy, shop, shortest, send, receive, more
        checked += 1
    print(n, m, total, "complete table checks", checked, "first conflict", first, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("buyers", type=int)
    p.add_argument("shoppers", type=int)
    p.add_argument("total", type=int)
    p.add_argument(
        "--actual", action="store_true", help="Also check the public simulator's starting plan."
    )
    a = p.parse_args()
    if min(a.buyers, a.shoppers) < 1 or a.total < max(a.buyers, a.shoppers):
        p.error("Every buyer and shopper needs a positive balance.")
    inspect(a.buyers, a.shoppers, a.total, a.actual)
