"""Compare paying after every dated room correction with waiting for the last edit.

From spec run python -m exploration.experiments.save_sequences 3 3.
The default is a $60 booking on each date and equal shares. For weighted
agreements and distinct prices in cents use 3 2 --cap 2 --prices 4571 6118.
The original ledger is settled, and each dated roster differs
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

Only share calculations and payment plans come from the rules engine.
The search models how far each dated edit reaches. Check interesting
results by applying the actual definitions in Casebook.
"""

import argparse
from collections import Counter
from functools import cache
from itertools import pairwise, permutations, product

from exploration.experiments._balances import Balances, Leg, rosters, shares, suggested
from exploration.experiments._settlement import settlement

from ._result import Result, show

type Order = tuple[int, ...]
type Cost = tuple[int, int]
type Plan = tuple[Leg, ...]


def workload(payments: Plan) -> Counter[int]:
    return Counter(member for sender, recipient, _ in payments for member in (sender, recipient))


def compare(
    definitions: tuple[tuple[int, ...], ...], prices: tuple[int, ...], orders: tuple[Order, ...]
) -> tuple[bool, bool, Cost]:
    """Compare every order with waiting and return the difference between the two date orders.

    Definition zero originally covered all bookings. Saving a new one
    affects only the interval up to the next saved definition.
    """
    end = len(definitions)

    @cache
    def change(left: int, start: int, right: int) -> Balances:
        difference = [0] * len(definitions[0])
        for price in prices[start - 1 : right - 1]:
            old, new = shares(definitions[left], price), shares(definitions[start], price)
            for i, (before, after) in enumerate(zip(old, new, strict=True)):
                difference[i] += before - after
        return tuple(difference)

    @cache
    def cheapest(left: int, right: int) -> Cost:
        """Try each first save, then minimize the two intervals it separates independently."""
        if left + 1 == right:
            return 0, 0
        options = []
        for first in range(left + 1, right):
            sends, cash = settlement(change(left, first, right))
            l_count, l_cash = cheapest(left, first)
            r_count, r_cash = cheapest(first, right)
            options.append((sends + l_count + r_count, cash + l_cash + r_cash))
        return min(options)

    changes = [change(0, bill, bill + 1) for bill in range(1, end)]
    final = tuple(map(sum, zip(*changes, strict=True)))
    waiting = suggested(final, unit_cents=1)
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
            transfers.extend(suggested(change(left, start, right), unit_cents=1))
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
    early, late = costs[chronological], costs[chronological[::-1]]
    return only_mixed, individual_saves, (early[0] - late[0], early[1] - late[1])


def run(members: int, prices: tuple[int, ...], cap: int) -> Result:
    """Vary the initial and corrected rosters. Each save must change an agreement."""
    options = rosters(members, cap)
    orders = tuple(permutations(range(1, len(prices) + 1)))
    groups = mixed = personal = 0
    differences: Counter[Cost] = Counter()
    best_cash = best_count = 0
    cash_example = count_example = None
    for definitions in product(options, repeat=len(prices) + 1):
        if any(a == b for a, b in pairwise(definitions)):
            continue
        only_mixed, individual_saves, (count, cash) = compare(definitions, prices, orders)
        groups += 1
        mixed += only_mixed
        personal += individual_saves
        differences[(count > 0) - (count < 0), (cash > 0) - (cash < 0)] += 1
        if cash < best_cash:
            best_cash, cash_example = cash, definitions
        if count < best_count:
            best_count, count_example = count, definitions
    return Result(
        "save_sequences",
        {"members": members, "prices_cents": prices, "cap": cap},
        "groups",
        {
            "groups": groups,
            "orders_per_group": len(orders),
            "only_mixed": mixed,
            "individual_saves": personal,
            "earliest_minus_latest": [
                {"transfer_sign": a, "cash_sign": b, "groups": n}
                for (a, b), n in sorted(differences.items())
            ],
            "max_saved_cents": -best_cash,
            "max_saved_transfers": -best_count,
        },
        {"cash": cash_example, "transfers": count_example},
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("members", type=int)
    parser.add_argument("dates", type=int)
    parser.add_argument(
        "--cap", type=int, default=1, help="Largest share weight. Zero means absent."
    )
    parser.add_argument("--prices", type=int, nargs="+", help="One price in cents per date.")
    args = parser.parse_args()
    if args.members < 2 or args.dates < 1 or args.cap < 1:
        parser.error("Use at least two members, one dated edit and a positive weight cap.")
    if args.prices is not None and (len(args.prices) != args.dates or min(args.prices) < 1):
        parser.error("Supply one positive price per date.")
    show(run(args.members, tuple(args.prices or [6000] * args.dates), args.cap))
