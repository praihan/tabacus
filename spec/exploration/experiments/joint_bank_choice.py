"""Check whether two individually compatible original payments can be kept together.

Run from spec with python -m exploration.experiments.joint_bank_choice 5 6.
Use all labeled nonzero balances up to the stated magnitude in $10 units,
or --sample N for a reproducible sample. Record one proper installment
on an originally suggested edge, try two other senders' original
payments, and compare the fewest transfers separately and jointly.
"""

import argparse
from collections import Counter
from itertools import combinations

from exploration.experiments.bank_outcomes import after, suggested
from exploration.experiments.dated_order import settlement
from exploration.experiments.full_payment_grid import states


def measure(b: tuple[int, ...], stats: Counter[str]) -> None:
    stats["groups"] += 1
    if sum(v < 0 for v in b) < 3:
        return
    start = suggested(b)
    for a, c, x in start:
        if x < 2:
            continue
        others = [leg for leg in start if leg[0] != a]
        for paid in range(1, x):
            bank = (a, c, paid)
            live = after(b, bank)
            length = settlement(live)[0]
            possible = [leg for leg in others if 1 + settlement(after(live, leg))[0] == length]
            for left, right in combinations(possible, 2):
                if left[0] == right[0]:
                    continue
                stats["both individually optimal"] += 1
                post = after(after(live, left), right)
                excess = 2 + settlement(post)[0] - length
                if excess:
                    if not stats["joint excess"]:
                        print(
                            "first",
                            b,
                            start,
                            bank,
                            suggested(live),
                            left,
                            right,
                            suggested(post),
                            flush=True,
                        )
                    stats["joint excess"] += 1
                    stats["diff recipients"] += left[1] != right[1]
                    assert excess == 1


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("members", type=int)
    p.add_argument("limit", type=int)
    p.add_argument("--sample", type=int)
    args = p.parse_args()
    if args.members < 5 or args.limit < 2 or (args.sample is not None and args.sample < 1):
        p.error("Use at least five members and a limit of at least two.")
    s = Counter()
    for b in states(args.members, args.limit, args.sample):
        measure(b, s)
    print(args, dict(s), flush=True)
