"""Check the small balanced components underlying the nine-person picnic lower bound.

Run from spec with python -m exploration.experiments.small_markets 25.
Use all sorted positive allocations through this total, in any common
monetary unit. Compare the three-by-two and three-by-three path criteria
to an independent path search. For four by four, count conflicts on
connected and disconnected shortest plans separately.
"""

import argparse
from collections import Counter
from itertools import product

from exploration.experiments.capped_paths import lengths
from exploration.experiments.workload_limits import objectives, partitions


def check(maximum: int) -> None:
    for n, m in ((3, 2), (3, 3), (4, 4)):
        counts = Counter()
        for total in range(max(n, m), maximum + 1):
            for buy, shop in product(partitions(total, n), partitions(total, m)):
                counts["groups"] += 1
                minimum, capped = lengths(buy, shop)
                connected = minimum == n + m - 1
                if n == 3 and connected:
                    counts["irreducible"] += 1
                    predicted = shop[-1] <= sum(buy[-2:]) and buy[-1] <= sum(shop[-2:])
                    assert predicted == (capped is not None), (buy, shop)
                if n == 4:
                    length, outgoing, incoming, joint = objectives(buy, shop)
                    assert minimum == length
                    if not connected:
                        counts["disconnected shortest plan"] += 1
                        assert joint, (buy, shop, outgoing, incoming)
                    if not joint:
                        counts["connected conflict"] += 1
        print(n, m, maximum, dict(counts), flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("maximum", type=int)
    args = p.parse_args()
    if args.maximum < 4:
        p.error("Use a total of at least four.")
    check(args.maximum)
