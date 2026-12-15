"""Compare two current-balance tie-breaks after one full payment.

Run from spec with python -m exploration.experiments.workload_refresh 3 6.
Two buyers owe equal amounts up to $60 each. Three creditors divide their
advances in $10 units. The proposed rule ranks by number of transfers, then
the largest number of sends assigned to one member, then the current sorted
transfer list. Explore every shortest plan by assigning creditors to buyers,
allowing one split creditor. Output transfer amounts are in $10 units.
"""

import argparse
from collections import Counter
from functools import lru_cache
from itertools import combinations

from exploration.experiments._balances import Leg, allocations, suggested

from ._result import Result, show

type Plan = tuple[Leg, ...]


@lru_cache(maxsize=4096)
def selections(first_debt: int, credits: tuple[int, ...]) -> tuple[Plan, Plan]:
    """Find the most even and the ordinary shortest plans for the same balances.

    Two buyers can always settle by splitting at most one creditor's claim.
    Try every subset of whole claims and each possible split on the remainder.
    """
    active = tuple(i for i, amount in enumerate(credits) if amount)
    balanced: tuple[int, int, Plan] | None = None
    ordinary: tuple[int, Plan] | None = None
    for count in range(len(active) + 1):
        for whole in combinations(active, count):
            remaining = first_debt - sum(credits[i] for i in whole)
            if remaining < 0:
                continue
            split_options: list[int | None] = [None]
            if remaining:
                split_options = [i for i in active if i not in whole and credits[i] > remaining]
            for split in split_options:
                legs = []
                for i in active:
                    amount = credits[i] if i in whole else 0
                    if i == split:
                        amount = remaining
                    if amount:
                        legs.append((1, i + 3, amount))
                    if amount < credits[i]:
                        legs.append((2, i + 3, credits[i] - amount))
                plan = tuple(sorted(legs))
                sends = sum(sender == 1 for sender, _, _ in plan)
                score = (len(plan), max(sends, len(plan) - sends), plan)
                if balanced is None or score < balanced:
                    balanced = score
                current = (len(plan), plan)
                if ordinary is None or current < ordinary:
                    ordinary = current
    assert balanced is not None and ordinary is not None
    return balanced[2], ordinary[1]


def after_payment(
    debt: int, credits: tuple[int, ...], transfer: tuple[int, int, int]
) -> tuple[int, tuple[int, ...]]:
    sender, recipient, amount = transfer
    remaining = list(credits)
    remaining[recipient - 3] -= amount
    return (debt - amount if sender == 1 else debt), tuple(remaining)


@lru_cache(maxsize=16_384)
def completed_workloads(
    debt: int, credits: tuple[int, ...], proposed: bool
) -> dict[tuple[int, int], int]:
    """Count ordered ways to finish when either buyer pays any full current suggestion."""
    balanced, ordinary = selections(debt, credits)
    plan = balanced if proposed else ordinary
    if not plan:
        return {(0, 0): 1}
    workloads: Counter[tuple[int, int]] = Counter()
    for transfer in plan:
        remaining_debt, remaining_credits = after_payment(debt, credits, transfer)
        outcomes = completed_workloads(remaining_debt, remaining_credits, proposed)
        for (ana, bo), orders in outcomes.items():
            workloads[ana + int(transfer[0] == 1), bo + int(transfer[0] == 2)] += orders
    return dict(workloads)


def busiest(plan: Plan) -> int:
    """Return the number of transfers assigned to the busier buyer."""
    first = sum(sender == 1 for sender, _, _ in plan)
    return max(first, len(plan) - first)


def compare(creditors: int, limit: int, all_orders: bool) -> Result:
    improved = best_reduction = 0
    reduction_example = None
    tried = changed = 0
    groups = can_worsen = always_worse = largest_gap = 0
    first_example = None
    for debt in range(1, limit + 1):
        for credits in allocations(2 * debt, creditors):
            groups += 1
            balanced, ordinary = selections(debt, credits)
            assert ordinary == suggested((-debt, -debt, *credits))
            initial_max = busiest(balanced)
            reduction = busiest(ordinary) - initial_max
            improved += int(reduction > 0)
            if reduction > best_reduction:
                best_reduction = reduction
                reduction_example = debt, credits, ordinary, balanced
            if all_orders:
                finished = completed_workloads(debt, credits, proposed=True)
                assert all(ana + bo == len(balanced) for ana, bo in finished)
                maxima = [max(pair) for pair in finished]
                can_worsen += int(max(maxima) > initial_max)
                always_worse += int(min(maxima) > initial_max)
                largest_gap = max(largest_gap, max(maxima) - initial_max)
            for index, transfer in enumerate(balanced):
                refreshed, _ = selections(*after_payment(debt, credits, transfer))
                expected = balanced[:index] + balanced[index + 1 :]
                tried += 1
                if refreshed != expected:
                    changed += 1
                    if first_example is None:
                        first_example = (debt, credits, balanced, transfer, refreshed)
    counts: dict[str, object] = {
        "groups": groups,
        "improved": improved,
        "largest_reduction": best_reduction,
        "full_payments": tried,
        "changed_unpaid": changed,
    }
    if all_orders:
        counts.update(can_worsen=can_worsen, always_worse=always_worse, largest_gap=largest_gap)
    return Result(
        "workload_refresh",
        {"creditors": creditors, "limit": limit, "orders": all_orders, "unit_cents": 1000},
        "groups",
        counts,
        {"reduction": reduction_example, "changed_unpaid": first_example},
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("creditors", type=int)
    parser.add_argument("limit", type=int)
    parser.add_argument(
        "--orders", action="store_true", help="Follow every order of full refreshed suggestions."
    )
    args = parser.parse_args()
    if args.creditors < 2 or 2 * args.limit < args.creditors:
        parser.error("Use at least two creditors and enough $10 units to cover all of them.")
    show(compare(args.creditors, args.limit, args.orders))
