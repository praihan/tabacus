"""Compute the minimum direct payment count independently of the simulator.

Each independently balanced group of n members can settle in at most n - 1
payments. Connecting those members requires at least n - 1 payments. Split
the balances into as many such groups as possible to find the minimum count.
The calculation ignores member order and makes no choice among tied plans.
"""

from functools import lru_cache
from itertools import combinations

type Amounts = tuple[int, ...]


@lru_cache(maxsize=50_000)
def _subsets(values: Amounts) -> tuple[Amounts, ...]:
    """Equal balances make many selections equivalent. Visit each distinct subset once."""
    return tuple(sorted({s for n in range(1, len(values) + 1) for s in combinations(values, n)}))


def _without(values: Amounts, used: Amounts) -> Amounts:
    result = list(values)
    for amount in used:
        result.remove(amount)
    return tuple(result)


@lru_cache(maxsize=100_000)
def _components(debts: Amounts, credits: Amounts) -> int:
    """Anchor each split on the smallest debt to avoid reordering the same components."""
    if not debts:
        return 0
    by_sum: dict[int, list[Amounts]] = {}
    for right in _subsets(credits):
        by_sum.setdefault(sum(right), []).append(right)
    best = 1
    for left in _subsets(debts):
        if left[0] != debts[0] or len(left) == len(debts):
            continue
        for right in by_sum.get(sum(left), []):
            tail = _components(_without(debts, left), _without(credits, right))
            best = max(best, 1 + tail)
    return best


def settlement(balances: Amounts) -> tuple[int, int]:
    """Return the fewest transfers and the amount the debtors need to send."""
    if sum(balances):
        raise ValueError("Balances must sum to zero.")
    debts = tuple(sorted(-x for x in balances if x < 0))
    credits = tuple(sorted(x for x in balances if x > 0))
    return len(debts) + len(credits) - _components(debts, credits), sum(credits)
