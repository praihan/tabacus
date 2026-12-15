"""Measure whose money would change hands after correcting two swapped class rosters.

From spec run python -m exploration.experiments.class_rosters 3 2.
Choose each pair of distinct, normalized rosters for the stated number of
pupils, with weights from zero through the cap. Zero means absent. Test
every starting-price residue modulo the two rosters' joint period. Both
classes start at that price. Increase the first fee by 1, 20 or 2000 cents.
Payments made while the wrong rosters are in use settle the entered ledger.
The amount still to move when both rosters are fixed is half the absolute
difference of the two marginal share vectors. This is an amount of money,
not the number of bank transfers. The underlying allocations use the simulator.
"""

import argparse
from collections import Counter
from collections.abc import Iterator
from itertools import combinations
from math import lcm

from exploration.experiments._balances import rosters, shares

from ._result import Result, show

type Roster = tuple[int, ...]


def growth(weights: Roster, rows: tuple[Roster, ...], price: int, delta: int) -> Roster:
    """Each full price period adds exactly each member's weight in cents to their share."""
    old_turn, old_pos = divmod(price, len(rows))
    new_turn, new_pos = divmod(price + delta, len(rows))
    return tuple(
        (new_turn - old_turn) * w + after - before
        for w, after, before in zip(weights, rows[new_pos], rows[old_pos], strict=True)
    )


def compare(pupils: int, cap: int, increases: tuple[int, ...]) -> Iterator[Result]:
    options = rosters(pupils, cap)
    rows = {w: tuple(shares(w, price) for price in range(sum(w))) for w in options}
    for delta in increases:
        counts: Counter[int] = Counter()
        example = None
        maximum = -1
        for left, right in combinations(options, 2):
            for price in range(lcm(sum(left), sum(right))):
                a = growth(left, rows[left], price, delta)
                b = growth(right, rows[right], price, delta)
                assert sum(a) == sum(b) == delta
                extra = sum(max(0, x - y) for x, y in zip(a, b, strict=True))
                counts[extra] += 1
                if extra > maximum:
                    maximum = extra
                    example = (left, right, price, a, b)
        yield Result(
            "class_rosters",
            {"pupils": pupils, "cap": cap, "increase_cents": delta},
            "trials",
            {
                "rosters": len(options),
                "trials": counts.total(),
                "no_repair": counts[0],
                "all_increase": counts[delta],
                "repair_exceeds_increase": sum(n for cost, n in counts.items() if cost > delta),
                "max_cents": maximum,
            },
            example,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pupils", type=int)
    parser.add_argument("cap", type=int)
    parser.add_argument("--increases", type=int, nargs="+", default=[1, 20, 2000])
    args = parser.parse_args()
    if args.pupils < 2 or args.cap < 1 or min(args.increases) < 1:
        parser.error("Use at least two pupils, a positive weight cap and positive increases.")
    for row in compare(args.pupils, args.cap, tuple(args.increases)):
        show(row)
