"""Can extra transfers lower the busiest sender's workload below every shortest plan?

From spec run python -m exploration.experiments.one_side_workload 3 4 25.
For each canonical allocation through the given total in $10 units, test
whether any route can lower the greatest number of sends by at least one
relative to its best value on a shortest plan. Incoming transfers are unlimited.
"""

import argparse
from itertools import product

from exploration.experiments.workload_limits import allowed, objectives, partitions


def run(n: int, m: int, k: int) -> None:
    first = None
    groups = success = 0
    for total in range(max(n, m), k + 1):
        for buyers, shops in product(partitions(total, n), partitions(total, m)):
            groups += 1
            short, send, recv, _ = objectives(buyers, shops)
            if (send - 1) * n <= short:
                continue
            upper = min(n + m - 1, (send - 1) * n)
            if allowed(buyers, shops, upper, send - 1, n):
                success += 1
                if first is None:
                    target = next(
                        length
                        for length in range(short + 1, upper + 1)
                        if allowed(buyers, shops, length, send - 1, n)
                    )
                    first = buyers, shops, short, send, recv, target
                    print("first", first, flush=True)
    print(n, m, k, "groups", groups, "extra reduces best sending count", success, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("buyers", type=int)
    p.add_argument("shoppers", type=int)
    p.add_argument("maximum", type=int)
    a = p.parse_args()
    if min(a.buyers, a.shoppers) < 1 or a.maximum < max(a.buyers, a.shoppers):
        p.error("Use positive sides and a total that covers each person.")
    run(a.buyers, a.shoppers, a.maximum)
