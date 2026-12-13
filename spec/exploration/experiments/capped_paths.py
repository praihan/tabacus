"""Find the fewest transfers with every sender and recipient limited to two.

From spec run python -m exploration.experiments.capped_paths 5,5,5,7 2,2,2,7,9.
Use any consistent positive unit. The graph of a shortest qualifying plan
has no cycle, since removing a cycle cannot increase any member's workload.
Without caps each balanced component can be settled on a tree. At degree two
a tree is a path. Enumerate balanced subsets and maximize the number of
components, requiring one alternating path on each subset when capped.
A forest with v vertices and k components has v-k transfers.
"""

import argparse
from functools import lru_cache
from itertools import combinations

type Amounts = tuple[int, ...]


@lru_cache(maxsize=50_000)
def subsets(values: Amounts) -> tuple[Amounts, ...]:
    return tuple(sorted({s for n in range(1, len(values) + 1) for s in combinations(values, n)}))


def without(values: Amounts, used: Amounts) -> Amounts:
    result = list(values)
    for amount in used:
        result.remove(amount)
    return tuple(result)


@lru_cache(maxsize=200_000)
def extend(current: Amounts, other: Amounts, flow: int) -> bool:
    """Match the amount on the entering edge; continue with the unassigned balance."""
    for i, amount in enumerate(current):
        if i and amount == current[i - 1]:
            continue
        if amount == flow:
            if len(current) == 1 and not other:
                return True
        elif (
            amount > flow and other and extend(other, current[:i] + current[i + 1 :], amount - flow)
        ):
            return True
    return False


@lru_cache(maxsize=100_000)
def path(buy: Amounts, shop: Amounts) -> bool:
    if abs(len(buy) - len(shop)) > 1:
        return False
    for left, right in ((buy, shop), (shop, buy)):
        if len(left) < len(right):
            continue
        for i, amount in enumerate(left):
            if i and left[i - 1] == amount:
                continue
            if extend(right, left[:i] + left[i + 1 :], amount):
                return True
    return False


@lru_cache(maxsize=100_000)
def components(buy: Amounts, shop: Amounts, capped: bool) -> int | None:
    if not buy:
        return 0
    by_sum: dict[int, list[Amounts]] = {}
    for right in subsets(shop):
        by_sum.setdefault(sum(right), []).append(right)
    best = None
    for left in subsets(buy):
        if left[0] != buy[0]:
            continue
        for right in by_sum.get(sum(left), []):
            if capped and not path(left, right):
                continue
            tail = components(without(buy, left), without(shop, right), capped)
            if tail is not None:
                best = max(best or 0, 1 + tail)
    return best


def lengths(buy: Amounts, shop: Amounts) -> tuple[int, int | None]:
    if not buy or not shop or sum(buy) != sum(shop) or min(*buy, *shop) <= 0:
        raise ValueError("The two positive sides must have the same total.")
    buy, shop = tuple(sorted(buy)), tuple(sorted(shop))
    size = len(buy) + len(shop)
    base = components(buy, shop, False)
    fitted = components(buy, shop, True)
    assert base is not None
    return size - base, None if fitted is None else size - fitted


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("buyers")
    p.add_argument("shoppers")
    args = p.parse_args()
    buy, shop = (tuple(map(int, side.split(","))) for side in (args.buyers, args.shoppers))
    print("Minimum and minimum with two transfers per member", lengths(buy, shop))
