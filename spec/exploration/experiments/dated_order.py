"""Compare the two save orders for dated split changes on two settled receipts.

Run from spec with python -m exploration.experiments.dated_order 3 2 6000 6000.
Prices are cents; weights run from absent (zero) to the cap. W is the
previous agreement on both receipts, U belongs on the earlier bill, V on
the later one. New definitions start on the dates of the two receipts.
Settle fully after each save. Compare the total cash and number of bank
transfers, allowing all original payments to remain in the ledger.
"""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import product
from math import gcd

from exploration.experiments.capped_paths import components
from exploration.experiments.class_rosters import growth, shares_by_residue

type Shares = tuple[int, ...]


def subtract(a: Shares, b: Shares) -> Shares:
    return tuple(x - y for x, y in zip(a, b, strict=True))


@lru_cache(maxsize=100_000)
def settlement(difference: Shares) -> tuple[int, int]:
    buyers = tuple(sorted(-a for a in difference if a < 0))
    if not buyers:
        return 0, 0
    shops = tuple(sorted(a for a in difference if a > 0))
    blocks = components(buyers, shops, False)
    assert blocks is not None
    return len(buyers) + len(shops) - blocks, sum(shops)


def count_members_and_cents(n: int, cap: int, price1: int, price2: int) -> None:
    rosters = [r for r in product(range(cap + 1), repeat=n) if gcd(*r) == 1]
    table = {}
    for roster in rosters:
        residues = shares_by_residue(roster)
        table[roster] = tuple(growth(roster, residues, 0, p) for p in (price1, price2))
    diffs = {}
    for old in rosters:
        for new in rosters:
            diffs[old, new] = tuple(
                subtract(i, j) for i, j in zip(table[old], table[new], strict=True)
            )
    hist: Counter[tuple[int, int]] = Counter()
    min_cash = 0
    min_transfers = 0
    first_cash = None
    first_count = None
    for w in rosters:
        for u in rosters:
            if u == w:
                continue
            first, spill = diffs[w, u]
            combined = tuple(x + y for x, y in zip(first, spill, strict=True))
            c1, m1 = settlement(combined)
            l1, d1 = settlement(first)
            for v in rosters:
                if u == v:
                    continue
                c2, m2 = settlement(diffs[u, v][1])
                l2, d2 = settlement(diffs[w, v][1])
                difference = (c1 + c2 - l1 - l2, m1 + m2 - d1 - d2)
                count, cash = difference
                hist[(count > 0) - (count < 0), (cash > 0) - (cash < 0)] += 1
                if cash < min_cash:
                    min_cash = cash
                    first_cash = (w, u, v, (c1 + c2, m1 + m2), (l1 + l2, d1 + d2))
                if count < min_transfers:
                    min_transfers = count
                    first_count = (w, u, v, (c1 + c2, m1 + m2), (l1 + l2, d1 + d2))
    print(
        n,
        cap,
        price1,
        price2,
        "ordered changes",
        hist.total(),
        "early minus late signs",
        dict(sorted(hist.items())),
        "largest early savings in cents",
        -min_cash,
        first_cash,
        "largest early savings in count",
        -min_transfers,
        first_count,
        flush=True,
    )


if __name__ == "__main__":
    pars = argparse.ArgumentParser(description=__doc__)
    pars.add_argument("members", type=int)
    pars.add_argument("cap", type=int)
    pars.add_argument("first", type=int)
    pars.add_argument("second", type=int)
    args = pars.parse_args()
    if args.members < 2 or min(args.cap, args.first, args.second) < 1:
        pars.error("Choose at least two members and positive weights and prices.")
    count_members_and_cents(args.members, args.cap, args.first, args.second)
