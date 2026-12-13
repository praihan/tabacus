"""Check every subset of written pastry payments in the bakery order family.

From spec run python -m exploration.experiments.pastry_subsets 8.
For each size from two to the given maximum, use the rules engine for the
original list, then for the remainder after each subset of pastry buyers
pays Dev as first instructed. Each unit is $10.
"""

import argparse
from itertools import combinations

from exploration.experiments.bank_outcomes import after, suggested


def check(count: int) -> None:
    dev, eli = count + 2, count + 3
    boxes = tuple(range(2, count + 2))
    balances = (-(count + 2), *([-1] * count), count + 1, count + 1)
    original = suggested(balances)
    assert original == ((1, dev, 1), (1, eli, count + 1), *((person, dev, 1) for person in boxes))
    live = after(balances, (1, eli, count))
    minimum = len(suggested(live))
    total = 0
    for size in range(count + 1):
        for subset in combinations(boxes, size):
            remaining = live
            for person in subset:
                remaining = after(remaining, (person, dev, 1))
            plan = suggested(remaining)
            extra = size + len(plan) - minimum
            assert extra == int(size == count)
            total += 1
    print("pastry orders", count, "subsets checked", total, "joint excess only for the full set")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("maximum", type=int)
    a = p.parse_args()
    if a.maximum < 2:
        p.error("Use at least two pastry orders.")
    for count in range(2, a.maximum + 1):
        check(count)
