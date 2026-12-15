"""Check whether correcting a fully reimbursed erroneous charge reverses its bank transfers.

From spec: python -m exploration.experiments.return_routes 3 3 8
Use positive $10 units, e.g. three buyers and three payers with total $80.
Every ordered allocation on both sides is tested. Pass --through to test
each feasible total up to that limit. The corrected charge contributes zero
and the cash transfers remain recorded. This models a mistaken charge, not
money received from a merchant.
"""

import argparse
from dataclasses import asdict, dataclass
from itertools import product

from exploration.experiments._balances import allocations, day, receipt, stamp
from tabacus_rules import (
    EditExpenseCharge,
    ExpenseId,
    MemberId,
    NonNegativeCents,
    PaymentId,
    RecordPayment,
    explore,
)

from ._result import Result, show


@dataclass
class Counts:
    groups: int = 0
    different: int = 0
    new_pairs: int = 0
    max_rerouted_cents: int = 0


def measure(buyers: tuple[int, ...], payers: tuple[int, ...], stats: Counts) -> None:
    balances = tuple(-amount for amount in buyers) + payers
    ledger = receipt(balances)
    sent = explore(ledger).suggested_payments
    for index, leg in enumerate(sent):
        reimbursement = RecordPayment(
            PaymentId(str(index)), day, leg.sender, leg.recipient, leg.amount_cents
        )
        ledger = ledger.with_change(reimbursement, by=leg.sender, recorded_at=stamp)
    assert not explore(ledger).suggested_payments
    zeroes = {MemberId(i): NonNegativeCents(0) for i in range(len(buyers) + 1, len(balances) + 1)}
    correction = EditExpenseCharge(ExpenseId("tickets"), NonNegativeCents(0), zeroes)
    corrected = explore(ledger.with_change(correction, by=MemberId(1), recorded_at=stamp))
    assert corrected.balances_cents == {MemberId(i): -x * 1000 for i, x in enumerate(balances, 1)}
    refunds = corrected.suggested_payments
    assert len(refunds) == len(sent)
    reverse = {(t.recipient, t.sender): t.amount_cents for t in sent}
    suggested = {(t.sender, t.recipient): t.amount_cents for t in refunds}
    stats.groups += 1
    stats.different += int(reverse != suggested)
    stats.new_pairs += int(suggested.keys() != reverse.keys())
    unchanged = sum(min(cents, reverse.get(pair, 0)) for pair, cents in suggested.items())
    stats.max_rerouted_cents = max(stats.max_rerouted_cents, 1000 * sum(buyers) - unchanged)


def search(buyers: int, payers: int, total: int) -> Result:
    counts = Counts()
    for debts, credits in product(allocations(total, buyers), allocations(total, payers)):
        measure(debts, credits, counts)
    return Result(
        "return_routes",
        {"buyers": buyers, "payers": payers, "total": total, "unit_cents": 1000},
        "groups",
        asdict(counts),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("buyers", type=int)
    parser.add_argument("payers", type=int)
    parser.add_argument("total", type=int)
    parser.add_argument("--through", action="store_true")
    args = parser.parse_args()
    lower = max(args.buyers, args.payers)
    if min(args.buyers, args.payers) < 1 or args.total < lower:
        parser.error("Each person must have at least one $10 unit.")
    for total in range(lower if args.through else args.total, args.total + 1):
        show(search(args.buyers, args.payers, total))


if __name__ == "__main__":
    main()
