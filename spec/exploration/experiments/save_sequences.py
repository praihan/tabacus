"""Compare paying after every dated room correction with waiting for the last edit.

From spec run python -m exploration.experiments.save_sequences 3 3.
Use every equal-share roster for the chosen members and one $60 booking
per date. The original ledger is settled, and each dated roster differs
from the one in effect immediately before it. All bank plans use the rules
simulator. An independent interval calculation checks the fewest possible
transfers across all save orders, breaking ties by cash moved.

Waiting for the final corrections minimizes both total transfers and cash
for the group. The actual payments made across any sequence settle the
final net balances. Each connected set of those payments balances on its
own. The same set can settle directly with at most one fewer transfer than
it has people, no more than the number of edges already used to connect it.
The net amount the final debtors owe is also a lower bound on the cash
that must move. Individual members can still handle fewer transactions
in a longer or more cash-intensive route, as in the solo rehearsal story.

With four people and three dates, 13,182 of 41,160 histories required an
order other than earliest-first or latest-first to minimize transfer count
when settling after every save. In 9,768 histories, at least one of the
six save orders gave some member less work than paying once at the end.
"""

import argparse
from collections import Counter
from functools import cache
from itertools import pairwise, permutations, product

from exploration.experiments.bank_outcomes import suggested as plan
from exploration.experiments.class_rosters import growth, shares_by_residue
from exploration.experiments.dated_order import settlement, subtract

type Amounts = tuple[int, ...]
type Order = tuple[int, ...]
type Cost = tuple[int, int]
type Plan = tuple[tuple[int, int, int], ...]


def plus(a: Amounts, b: Amounts) -> Amounts:
    return tuple(x + y for x, y in zip(a, b, strict=True))


def workload(payments: Plan) -> Counter[int]:
    return Counter(member for sender, recipient, _ in payments for member in (sender, recipient))


def compare(shares: tuple[Amounts, ...], orders: tuple[Order, ...]) -> tuple[bool, bool]:
    """Index zero denotes the original rule. Each additional row is the final roster for that date."""
    end = len(shares)

    @cache
    def change(left: int, start: int, right: int) -> Amounts:
        # All bookings have the same price, so their individual changes are identical.
        return tuple((right - start) * v for v in subtract(shares[left], shares[start]))

    @cache
    def cheapest(left: int, right: int) -> Cost:
        if left + 1 == right:
            return 0, 0
        options = []
        for first in range(left + 1, right):
            sends, cash = settlement(change(left, first, right))
            l_count, l_cash = cheapest(left, first)
            r_count, r_cash = cheapest(first, right)
            options.append((sends + l_count + r_count, cash + l_cash + r_cash))
        return min(options)

    final = tuple(0 for _ in shares[0])
    for bill in range(1, end):
        final = plus(final, change(0, bill, bill + 1))
    waiting = plan(final)
    waiting_work = workload(waiting)
    waiting_cash = sum(cents for _, _, cents in waiting)
    costs = {}
    individual_saves = False
    for order in orders:
        saved = {0, end}
        transfers = []
        for start in order:
            left = max(i for i in saved if i < start)
            right = min(i for i in saved if i > start)
            transfers.extend(plan(change(left, start, right)))
            saved.add(start)
        counts = workload(tuple(transfers))
        individual_saves |= any(counts[p] < degree for p, degree in waiting_work.items())
        cost = (len(transfers), sum(cents for _, _, cents in transfers))
        assert cost[0] >= len(waiting) and cost[1] >= waiting_cash
        costs[order] = cost
    optimum = cheapest(0, end)
    assert optimum == min(costs.values())
    chronological = tuple(range(1, end))
    only_mixed = optimum[0] < min(costs[chronological][0], costs[chronological[::-1]][0])
    return only_mixed, individual_saves


def run(members: int, dates: int) -> None:
    rosters = [r for r in product(range(2), repeat=members) if any(r)]
    shares = [growth(r, shares_by_residue(r), 0, 6000) for r in rosters]
    orders = tuple(permutations(range(1, dates + 1)))
    groups = mixed = personal = 0
    for definitions in product(shares, repeat=dates + 1):
        if any(a == b for a, b in pairwise(definitions)):
            continue
        only_mixed, individual_saves = compare(definitions, orders)
        groups += 1
        mixed += only_mixed
        personal += individual_saves
    print(
        "Groups",
        groups,
        "save orders per group",
        len(orders),
        "only a mixed order minimizes transfer count",
        mixed,
        "some member handles fewer transfers with an interim payment",
        personal,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("members", type=int)
    parser.add_argument("dates", type=int)
    args = parser.parse_args()
    if args.members < 2 or args.dates < 1:
        parser.error("Use at least two members and one dated edit.")
    run(args.members, args.dates)
