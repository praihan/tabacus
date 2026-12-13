"""Compare all four clearance outcomes of two bank installments and a third sender's instruction.

From spec run python -m exploration.experiments.bank_outcomes 5 4. Use
every labeled nonzero balance within the given $10 limit, or a seeded
sample. Two different debtors each schedule a proper $10-unit installment
on an original suggestion. Inspect each third debtor's full transfer that
is displayed if neither or both banks clear. Check if doing it still costs
the fewest actions when just one clears. Each trial's amounts remain real
debts and credits. Cash timing and choosing a plan are story assumptions.
"""

import argparse
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations

from exploration.experiments.full_payment_grid import day, stamp, states
from tabacus_rules import (
    AddExpense,
    Circle,
    ExpenseId,
    MemberId,
    NonNegativeCents,
    ShareWeight,
    SplitWeights,
    explore,
)

type Leg = tuple[int, int, int]
type Balances = tuple[int, ...]


def after(balances: Balances, leg: Leg) -> Balances:
    updated = list(balances)
    a, b, x = leg
    updated[a - 1] += x
    updated[b - 1] -= x
    return tuple(updated)


@lru_cache(maxsize=60_000)
def suggested(balances: Balances) -> tuple[Leg, ...]:
    if not any(balances):
        return ()
    members = {MemberId(i): str(i) for i in range(1, len(balances) + 1)}
    payers = {m: NonNegativeCents(1000 * balances[m - 1]) for m in members if balances[m - 1] > 0}
    weights = SplitWeights(
        {m: ShareWeight(-balances[m - 1]) for m in members if balances[m - 1] < 0}
    )
    bill = AddExpense(
        ExpenseId("cost"), day, NonNegativeCents(sum(payers.values())), payers, weights
    )
    group = Circle.create("Tickets", members).with_change(bill, by=MemberId(1), recorded_at=stamp)
    return tuple(
        (t.sender, t.recipient, t.amount_cents // 1000) for t in explore(group).suggested_payments
    )


@dataclass
class Stats:
    groups: int = 0
    bank_pairs: int = 0
    common_legs: int = 0
    disappears: int = 0
    extra: int = 0
    max_extra: int = 0
    witness: tuple | None = None


def measure(balances: Balances, stats: Stats) -> None:
    stats.groups += 1
    if sum(v < 0 for v in balances) < 3:
        return
    original = suggested(balances)
    for (a, b, x), (c, d, y) in combinations(original, 2):
        if a == c:
            continue
        other = [t for t in original if t[0] not in (a, c)]
        if not other:
            continue
        for amount in range(1, x):
            first = (a, b, amount)
            one = after(balances, first)
            p1 = suggested(one)
            for paid in range(1, y):
                second = (c, d, paid)
                two = after(balances, second)
                p2 = suggested(two)
                both = suggested(after(one, second))
                stats.bank_pairs += 1
                for candidate in other:
                    if candidate not in both:
                        continue
                    stats.common_legs += 1
                    if candidate in p1 and candidate in p2:
                        continue
                    stats.disappears += 1
                    gaps = tuple(
                        1 + len(suggested(after(b, candidate))) - len(plan)
                        for b, plan in ((one, p1), (two, p2))
                    )
                    assert min(gaps) >= 0
                    largest = max(gaps)
                    if largest:
                        stats.extra += 1
                        if largest > stats.max_extra:
                            stats.max_extra = largest
                            stats.witness = (
                                balances,
                                original,
                                first,
                                second,
                                candidate,
                                p1,
                                p2,
                                both,
                                gaps,
                            )


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("members", type=int)
    p.add_argument("limit", type=int)
    p.add_argument("--sample", type=int)
    args = p.parse_args()
    if args.members < 5 or args.limit < 2 or (args.sample is not None and args.sample < 1):
        p.error("Use at least five members, a limit of at least two, and a positive sample size.")
    s = Stats()
    for b in states(args.members, args.limit, args.sample):
        measure(b, s)
    print(s, flush=True)


if __name__ == "__main__":
    main()
