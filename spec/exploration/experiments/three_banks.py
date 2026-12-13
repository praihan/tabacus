"""Check third-party suggestions against the intermediate outcomes of three banks.

From spec run python -m exploration.experiments.three_banks 7 3.
Give three distinct senders proper installments on original suggestions.
Measure each other sender's original instruction that also appears with all
three cleared. Only scenario assumptions determine what each bank does.
All sums here are in $10 increments. Exact minima for intermediate cases
use balanced components. The original and final lists use the rules engine.
"""

import argparse
from collections import Counter
from itertools import combinations, product

from exploration.experiments.bank_outcomes import after, suggested
from exploration.experiments.dated_order import settlement
from exploration.experiments.full_payment_grid import states


def measure(balances: tuple[int, ...], counts: Counter[str]) -> None:
    counts["groups"] += 1
    if sum(v < 0 for v in balances) < 4:
        return
    original = suggested(balances)
    for triple in combinations(original, 3):
        if min(x for a, b, x in triple) < 2 or len({a for a, b, x in triple}) != 3:
            continue
        candidates = [c for c in original if all(c[0] != a for a, b, x in triple)]
        for amounts in product(*(range(1, x) for a, b, x in triple)):
            banks = tuple((a, b, x) for (a, b, _), x in zip(triple, amounts, strict=True))
            outcomes = [balances]
            for bank in banks:
                outcomes.extend([after(o, bank) for o in outcomes])
            final = suggested(outcomes[-1])
            counts["schedules"] += 1
            for candidate in candidates:
                if candidate not in final:
                    continue
                counts["endpoint matches"] += 1
                gaps = []
                for index, state in enumerate(outcomes[1:-1], 1):
                    a, b, x = candidate
                    assert x <= min(-state[a - 1], state[b - 1])
                    now = settlement(state)[0]
                    gap = 1 + settlement(after(state, candidate))[0] - now
                    assert 0 <= gap <= 2
                    if index.bit_count() == 1 or x in (-state[a - 1], state[b - 1]):
                        assert gap <= 1
                    gaps.append(gap)
                m = max(gaps)
                if m == 2 and not counts["extra 2"]:
                    print(
                        "two-extra witness",
                        balances,
                        original,
                        banks,
                        candidate,
                        tuple(gaps),
                        flush=True,
                    )
                counts[f"extra {m}"] += 1


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("size", type=int)
    p.add_argument("limit", type=int)
    p.add_argument("--sample", type=int)
    args = p.parse_args()
    if args.size < 6 or args.limit < 2 or (args.sample is not None and args.sample < 1):
        p.error("Use at least six people, a limit of at least two and a positive sample size.")
    counts = Counter()
    for balances in states(args.size, args.limit, args.sample):
        measure(balances, counts)
    print(args, dict(counts), flush=True)
