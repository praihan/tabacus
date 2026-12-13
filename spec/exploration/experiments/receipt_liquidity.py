"""Check when a group can finish paying specific receipts with money already available.

Run from spec with python -m exploration.experiments.receipt_liquidity 3 2.
For every directed receipt graph with amounts from zero through the bound,
give each member their net debt as opening cash. Also try one extra unit
on any single member. Compare exact search with the funded-component
criterion at every reachable snapshot. Zero-value edges are absent.
"""

import argparse
from collections import Counter
from functools import cache
from itertools import permutations, product

type Amounts = tuple[int, ...]


def check(members: int, maximum: int) -> None:
    edges = tuple(permutations(range(members), 2))
    counts: Counter[str] = Counter()

    def component_check(due: Amounts, cash: Amounts) -> bool:
        connected = [set() for _ in cash]
        for (a, b), amount in zip(edges, due, strict=True):
            if amount:
                connected[a].add(b)
                connected[b].add(a)
        funded = {i for i, amount in enumerate(cash) if amount and connected[i]}
        frontier = list(funded)
        while frontier:
            i = frontier.pop()
            more = connected[i] - funded
            funded.update(more)
            frontier.extend(more)
        return all(not nb or i in funded for i, nb in enumerate(connected))

    @cache
    def reachable(due: Amounts, cash: Amounts) -> bool:
        # Try all next one-unit payments, including ones that prevent later completion.
        counts["distinct snapshots"] += 1
        possible = not any(due)
        for e, ((a, b), amount) in enumerate(zip(edges, due, strict=True)):
            if amount and cash[a]:
                remaining = list(due)
                remaining[e] -= 1
                wallet = list(cash)
                wallet[a] -= 1
                wallet[b] += 1
                possible |= reachable(tuple(remaining), tuple(wallet))
        assert possible == component_check(due, cash), (due, cash, possible)
        if any(due) and not possible:
            counts["unfinished and impossible"] += 1
            if any(cash):
                counts["cash present elsewhere"] += 1
        return possible

    for due in product(range(maximum + 1), repeat=len(edges)):
        if not any(due):
            continue
        net = [0] * members
        for (a, b), amount in zip(edges, due, strict=True):
            net[a] += amount
            net[b] -= amount
        budget = tuple(max(amount, 0) for amount in net)
        for extra in range(-1, members):
            opening = tuple(available + (i == extra) for i, available in enumerate(budget))
            counts["starting configurations"] += 1
            reachable(due, opening)
    print(members, maximum, dict(counts), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("members", type=int)
    p.add_argument("maximum", type=int)
    args = p.parse_args()
    if args.members < 2 or args.maximum < 1:
        p.error("Use at least two members and a positive amount.")
    check(args.members, args.maximum)
