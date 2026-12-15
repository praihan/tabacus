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

from exploration.experiments._balances import after, states, suggested
from exploration.experiments._settlement import settlement

from ._result import Result, show


def measure(b: tuple[int, ...], stats: Counter[str], example: dict[str, object]) -> None:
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
                stats["eligible_pairs"] += 1
                post = after(after(live, left), right)
                excess = 2 + settlement(post)[0] - length
                if excess:
                    if not example:
                        example.update(
                            balances=b,
                            original=start,
                            installment=bank,
                            live=suggested(live),
                            left=left,
                            right=right,
                            remaining=suggested(post),
                        )
                    stats["extra_transfer"] += 1
                    stats["different_recipients"] += left[1] != right[1]
                    assert excess == 1


def search(members: int, limit: int, sample: int | None = None) -> Result:
    stats: Counter[str] = Counter(
        groups=0, eligible_pairs=0, extra_transfer=0, different_recipients=0
    )
    example: dict[str, object] = {}
    for balances in states(members, limit, sample):
        measure(balances, stats, example)
    return Result(
        "joint_bank_choice",
        {"members": members, "limit": limit, "sample": sample, "unit_cents": 1000},
        "eligible_pairs",
        dict(stats),
        example or None,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("members", type=int)
    p.add_argument("limit", type=int)
    p.add_argument("--sample", type=int)
    args = p.parse_args()
    if args.members < 5 or args.limit < 2 or (args.sample is not None and args.sample < 1):
        p.error("Use at least five members and a limit of at least two.")
    show(search(args.members, args.limit, args.sample))
