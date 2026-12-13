"""Compare the current plan with the smallest possible maximum number of sends.

Run from spec with python -m exploration.experiments.lunch_effort 3 10.
Two members owe equal amounts. Test all ordered positive $10 allocations
among the requested number of creditors, covering debts from $10 to the
per-person limit in $10 units. Each possible merchant allocation counts once.

With two debtors, giving each creditor entirely to one debtor is optimal
if a subset matches the first debt. Otherwise exactly one creditor must
split, and walking the creditors in order always constructs such a plan.
Enumerating whole-creditor subsets and the optional split therefore covers
all shortest alternatives. It also checks the actual simulator's plan count.
"""

import argparse
from dataclasses import dataclass
from itertools import combinations

from exploration.experiments.full_payment_grid import receipt
from exploration.experiments.return_routes import allocations
from tabacus_rules import explore


def best_counts(debt: int, credits: tuple[int, ...]) -> tuple[int, int]:
    size = len(credits)
    best = (size + 2, size + 1)
    for count in range(size + 1):
        for whole in combinations(range(size), count):
            left = debt - sum(credits[i] for i in whole)
            if left == 0:
                best = min(best, (size, max(count, size - count)))
            elif left > 0 and any(credits[i] > left for i in range(size) if i not in whole):
                best = min(best, (size + 1, max(count + 1, size - count)))
    return best


@dataclass
class Totals:
    plans: int = 0
    could_reduce_maximum: int = 0
    biggest_reduction: int = 0
    example: tuple[int, tuple[int, ...], int, int] | None = None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("creditors", type=int)
    parser.add_argument("limit", type=int)
    args = parser.parse_args()
    if args.creditors < 2 or args.limit * 2 < args.creditors:
        parser.error("Use at least two creditors and a total that can cover every creditor.")
    totals = Totals()
    for debt in range(1, args.limit + 1):
        for credits in allocations(2 * debt, args.creditors):
            plan = explore(receipt((-debt, -debt, *credits))).suggested_payments
            ana_legs = sum(leg.sender == 1 for leg in plan)
            actual = max(ana_legs, len(plan) - ana_legs)
            shortest, evenest = best_counts(debt, credits)
            assert len(plan) == shortest and actual >= evenest
            diff = actual - evenest
            totals.plans += 1
            totals.could_reduce_maximum += int(diff > 0)
            if diff > totals.biggest_reduction:
                totals.biggest_reduction = diff
                totals.example = (debt, credits, actual, evenest)
    print(f"creditors={args.creditors} max_personal_debt_units={args.limit}", totals)


if __name__ == "__main__":
    main()
