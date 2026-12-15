"""Count bystanders whose payment instructions change after a one-cent payer correction.

From spec run python -m exploration.experiments.contribution_changes 5 3.
The first receipt produces every labeled, balanced set of debts and credits
in $10 increments up to $30. Two creditors independently share a $36 meal
and initially pay $18 each. Move one cent of its merchant contributions in
each direction. No debtor paid for or shared the meal.

--sample N selects N seeded groups. For larger exhaustive runs --first K
restricts the first member's signed balance to K units of $10. The strata
are disjoint. All comparisons use the public simulator on actual expenses.
"""

import argparse
from collections import Counter
from dataclasses import asdict, dataclass
from itertools import combinations

from exploration.experiments._balances import day, receipt, stamp, states
from tabacus_rules import (
    AddExpense,
    Circle,
    EditExpenseCharge,
    ExpenseId,
    MemberId,
    NonNegativeCents,
    ShareWeight,
    SplitWeights,
    Transfer,
    explore,
)

from ._result import Result, show

meal = ExpenseId("creditors-meal")


def outgoing(plan: tuple[Transfer, ...]) -> dict[MemberId, Counter[MemberId]]:
    amounts: dict[MemberId, Counter[MemberId]] = {}
    for item in plan:
        amounts.setdefault(item.sender, Counter())[item.recipient] += item.amount_cents
    return amounts


@dataclass
class Counts:
    groups: int = 0
    corrections: int = 0
    changed_any: int = 0
    moved_whole_payment: int = 0
    max_whole_senders: int = 0
    max_affected_senders: int = 0
    max_moved_cents: int = 0
    outside_creditor_overpaid: int = 0
    max_outside_overpaid_cents: int = 0
    most_whole: tuple[tuple[int, ...], int, int] | None = None
    largest_outside: tuple[tuple[int, ...], int, int, int] | None = None


def compare(
    balances: tuple[int, ...],
    before: dict[MemberId, Counter[MemberId]],
    corrected: Circle,
    lower: MemberId,
    higher: MemberId,
    counts: Counts,
) -> None:
    after = explore(corrected)
    fresh = outgoing(after.suggested_payments)
    affected = whole = moved = outside = 0
    for sender, old in before.items():
        new = fresh[sender]
        assert old.total() == new.total() == -after.balances_cents[sender]
        surplus = old - new
        affected += int(bool(surplus))
        whole += int(old.keys().isdisjoint(new))
        moved += surplus.total()
        # If just this sender keeps their old instructions, a third creditor
        # overcollects by the positive difference at their own member ID.
        for creditor, cents in surplus.items():
            if creditor != lower and creditor != higher:
                outside = max(outside, cents)
                if cents > counts.max_outside_overpaid_cents:
                    counts.max_outside_overpaid_cents = cents
                    counts.largest_outside = (balances, lower, higher, sender)
    if whole > counts.max_whole_senders:
        counts.max_whole_senders = whole
        counts.most_whole = (balances, lower, higher)
    counts.corrections += 1
    counts.changed_any += int(affected > 0)
    counts.moved_whole_payment += int(whole > 0)
    counts.max_affected_senders = max(counts.max_affected_senders, affected)
    counts.max_moved_cents = max(counts.max_moved_cents, moved)
    counts.outside_creditor_overpaid += int(outside > 0)


def probe(balances: tuple[int, ...], counts: Counts) -> None:
    ledger = receipt(balances)
    base = explore(ledger)
    before = outgoing(base.suggested_payments)
    creditors = [member for member, amount in base.balances_cents.items() if amount > 0]
    for a, b in combinations(creditors, 2):
        initial = AddExpense(
            meal,
            day,
            NonNegativeCents(3600),
            {a: NonNegativeCents(1800), b: NonNegativeCents(1800)},
            SplitWeights({a: ShareWeight(1), b: ShareWeight(1)}),
        )
        supper = ledger.with_change(initial, by=a, recorded_at=stamp)
        assert explore(supper).suggested_payments == base.suggested_payments
        for lower, higher in ((a, b), (b, a)):
            corrected = EditExpenseCharge(
                meal,
                NonNegativeCents(3600),
                {lower: NonNegativeCents(1799), higher: NonNegativeCents(1801)},
            )
            compare(
                balances,
                before,
                supper.with_change(corrected, by=a, recorded_at=stamp),
                lower,
                higher,
                counts,
            )
    counts.groups += 1


def search(size: int, limit: int, sample: int | None = None, first: int | None = None) -> Result:
    totals = Counts()
    for balances in states(size, limit, sample):
        if first is None or first == balances[0]:
            probe(balances, totals)
    counts = asdict(totals)
    examples = {key: counts.pop(key) for key in ("most_whole", "largest_outside")}
    return Result(
        "contribution_changes",
        {"members": size, "limit": limit, "sample": sample, "first": first, "unit_cents": 1000},
        "corrections",
        counts,
        examples,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("size", type=int)
    parser.add_argument("limit", type=int)
    parser.add_argument("--sample", type=int)
    parser.add_argument("--first", type=int)
    args = parser.parse_args()
    if args.size < 4 or args.limit < 2 or (args.sample is not None and args.sample < 1):
        parser.error("Use at least four people, a limit of at least two, and a positive sample.")
    if args.first is not None and (
        not 0 < abs(args.first) <= args.limit or args.sample is not None
    ):
        parser.error("--first requires an exhaustive grid and a nonzero balance within the limit.")
    show(search(args.size, args.limit, args.sample, args.first))


if __name__ == "__main__":
    main()
