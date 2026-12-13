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
from itertools import combinations, product
from math import gcd, lcm

from exploration.experiments.full_payment_grid import day, stamp
from tabacus_rules import (
    AddExpense,
    Circle,
    ExpenseId,
    MemberId,
    NonNegativeCents,
    ShareWeight,
    SplitWeights,
    explore,
)

type Roster = tuple[int, ...]


def shares_by_residue(weights: Roster) -> tuple[Roster, ...]:
    ids = tuple(MemberId(i + 1) for i in range(len(weights)))
    roster = SplitWeights(
        {person: ShareWeight(w) for person, w in zip(ids, weights, strict=True) if w}
    )
    participants = Circle.create("Class", {person: str(person) for person in ids})
    rows = []
    for price in range(sum(weights)):
        bill = AddExpense(ExpenseId("class"), day, NonNegativeCents(price), ids[0], roster)
        view = explore(participants.with_change(bill, by=ids[0], recorded_at=stamp))
        shares = view.expenses[bill.expense_id].shares_cents
        rows.append(tuple(shares.get(person, 0) for person in ids))
    return tuple(rows)


def growth(weights: Roster, rows: tuple[Roster, ...], price: int, delta: int) -> Roster:
    old_turn, old_pos = divmod(price, len(rows))
    new_turn, new_pos = divmod(price + delta, len(rows))
    return tuple(
        (new_turn - old_turn) * w + after - before
        for w, after, before in zip(weights, rows[new_pos], rows[old_pos], strict=True)
    )


def compare(pupils: int, cap: int, increases: tuple[int, ...]) -> None:
    rosters = [w for w in product(range(cap + 1), repeat=pupils) if gcd(*w) == 1]
    rows = {w: shares_by_residue(w) for w in rosters}
    for delta in increases:
        counts: Counter[int] = Counter()
        example = None
        maximum = -1
        for left, right in combinations(rosters, 2):
            for price in range(lcm(sum(left), sum(right))):
                a = growth(left, rows[left], price, delta)
                b = growth(right, rows[right], price, delta)
                assert sum(a) == sum(b) == delta
                extra = sum(max(0, x - y) for x, y in zip(a, b, strict=True))
                counts[extra] += 1
                if extra > maximum:
                    maximum = extra
                    example = (left, right, price, a, b)
        print(
            "pupils",
            pupils,
            "cap",
            cap,
            "increase cents",
            delta,
            "rosters",
            len(rosters),
            "trials",
            counts.total(),
            "no repair",
            counts[0],
            "all increase",
            counts[delta],
            "repair exceeds increase",
            sum(n for cost, n in counts.items() if cost > delta),
            "max cents",
            maximum,
            "example",
            example,
            flush=True,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pupils", type=int)
    parser.add_argument("cap", type=int)
    parser.add_argument("--increases", type=int, nargs="+", default=[1, 20, 2000])
    args = parser.parse_args()
    if args.pupils < 2 or args.cap < 1 or min(args.increases) < 1:
        parser.error("Use at least two pupils, a positive weight cap and positive increases.")
    compare(args.pupils, args.cap, tuple(args.increases))
