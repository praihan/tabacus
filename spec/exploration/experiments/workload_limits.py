"""Find shortest direct settlement plans subject to limits on sends and receipts.

From spec run python -m exploration.experiments.workload_limits 3 4 12.
Amounts are in $10 units. For each total, enumerate nondecreasing positive
allocations on both sides. Relabeling people preserves attainable workloads.
A shortest plan has no cycle: alternating an amount around a cycle lets one
edge disappear. Every forest has a leaf, so some transfer exhausts either a
buyer's remaining debt or a shopper's remaining claim. Try each such pair
with its smaller remaining amount. A state also tracks remaining capacity
for transfers. If the two separate optima conflict at the shortest length,
also find the least extra transfers that would make them compatible. A
cycle can always be removed without increasing anyone's degree, so the same
forest search also decides whether the two limits are attainable at all.
Separately count groups that can reduce peak sends by accepting extra deposits.
"""

import argparse
from collections.abc import Iterator
from functools import lru_cache
from itertools import product

from ._result import Result, show

type Side = tuple[tuple[int, int], ...]


def partitions(total: int, size: int, floor: int = 1) -> Iterator[tuple[int, ...]]:
    if size == 1:
        if total >= floor:
            yield (total,)
        return
    for first in range(floor, total // size + 1):
        for tail in partitions(total - first, size - 1, first):
            yield first, *tail


def reduce_side(side: Side, index: int, paid: int) -> Side:
    amount, cap = side[index]
    remaining = side[:index] + side[index + 1 :]
    if amount > paid:
        remaining = tuple(sorted((*remaining, (amount - paid, cap - 1))))
    return remaining


@lru_cache(maxsize=200_000)
def feasible(buyers: Side, shoppers: Side, edges: int) -> bool:
    if not buyers:
        return not shoppers
    if max(len(buyers), len(shoppers)) > edges or min(
        sum(c for _, c in buyers), sum(c for _, c in shoppers)
    ) < max(len(buyers), len(shoppers)):
        return False
    for i, (debt, sends) in enumerate(buyers):
        if i and buyers[i] == buyers[i - 1]:
            continue
        for j, (credit, receipts) in enumerate(shoppers):
            if j and shoppers[j] == shoppers[j - 1]:
                continue
            if (sends == 1 and credit < debt) or (receipts == 1 and debt < credit):
                continue
            paid = min(debt, credit)
            if feasible(reduce_side(buyers, i, paid), reduce_side(shoppers, j, paid), edges - 1):
                return True
    return False


def allowed(
    buy: tuple[int, ...], shop: tuple[int, ...], length: int, outgoing: int, incoming: int
) -> bool:
    return feasible(
        tuple((a, outgoing) for a in sorted(buy)),
        tuple((a, incoming) for a in sorted(shop)),
        length,
    )


def objectives(buy: tuple[int, ...], shop: tuple[int, ...]) -> tuple[int, int, int, bool]:
    n, m = len(buy), len(shop)
    length = next(k for k in range(max(n, m), n + m) if allowed(buy, shop, k, m, n))
    sends = next(k for k in range(-(-length // n), m + 1) if allowed(buy, shop, length, k, n))
    receives = next(k for k in range(-(-length // m), n + 1) if allowed(buy, shop, length, m, k))
    return length, sends, receives, allowed(buy, shop, length, sends, receives)


def fewer_sends(
    buy: tuple[int, ...], shop: tuple[int, ...], shortest: int, sends: int
) -> int | None:
    """Find the first longer plan that eases the busiest sender's load with no receipt cap."""
    n, m = len(buy), len(shop)
    upper = min(n + m - 1, (sends - 1) * n)
    for length in range(shortest + 1, upper + 1):
        if allowed(buy, shop, length, sends - 1, n):
            return length
    return None


def inspect(n: int, m: int, total: int) -> Result:
    groups = conflicts = 0
    extra_works = lower_sends = 0
    first_reduction = None
    first_by_cost: dict[int | None, tuple[tuple[int, ...], tuple[int, ...]]] = {}
    for buy, shop in product(partitions(total, n), partitions(total, m)):
        length, sends, receives, compatible = objectives(buy, shop)
        groups += 1
        if target := fewer_sends(buy, shop, length, sends):
            lower_sends += 1
            if first_reduction is None:
                first_reduction = buy, shop, length, sends, target
        if not compatible:
            conflicts += 1
            upper = min(n + m - 1, n * sends, m * receives)
            extra = next(
                (
                    k - length
                    for k in range(length + 1, upper + 1)
                    if allowed(buy, shop, k, sends, receives)
                ),
                None,
            )
            extra_works += int(extra is not None)
            first_by_cost.setdefault(extra, (buy, shop))
    return Result(
        "workload_limits",
        {"buyers": n, "shoppers": m, "total": total, "unit_cents": 1000},
        "groups",
        {
            "groups": groups,
            "conflicts": conflicts,
            "extra_works": extra_works,
            "lower_sends": lower_sends,
        },
        {
            "first_reduction": first_reduction,
            "by_extra": [
                {"extra": k, "buyers": a, "shoppers": b} for k, (a, b) in first_by_cost.items()
            ],
        },
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("buyers", type=int)
    parser.add_argument("shoppers", type=int)
    parser.add_argument("total", type=int)
    parser.add_argument("--through", action="store_true")
    args = parser.parse_args()
    if min(args.buyers, args.shoppers) < 1 or args.total < max(args.buyers, args.shoppers):
        parser.error("Every buyer and shopper needs a positive balance.")
    for t in range(max(args.buyers, args.shoppers) if args.through else args.total, args.total + 1):
        show(inspect(args.buyers, args.shoppers, t))
