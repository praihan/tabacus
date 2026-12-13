"""Measure forwarding when the partial payer finishes the original instructions.

Run from spec with python -m exploration.experiments.scheduled_grid 5 4.
For every signed balance vector on the full-payment experiment's grid, apply
each proper $10 installment to each starting suggestion. The installment
payer finishes their OLD list minus the installment. Everyone else pays the
refreshed list. Count what original creditors would then have to forward.
Each installment starts a new trial. Timing and bank schedules are assumptions.
"""

import argparse
from collections import Counter
from dataclasses import dataclass

from exploration.experiments.full_payment_grid import day, receipt, stamp, states
from tabacus_rules import MemberId, PaymentId, PositiveCents, RecordPayment, Transfer, explore


@dataclass
class Totals:
    trials: int = 0
    forwarding: int = 0
    multiple_forwarders: int = 0
    largest_forward_cents: int = 0

    def add(self, surplus: Counter[MemberId]) -> None:
        self.trials += 1
        self.forwarding += int(bool(surplus))
        self.multiple_forwarders += int(len(surplus) > 1)
        self.largest_forward_cents = max(self.largest_forward_cents, surplus.total())


def by_recipient(plan: tuple[Transfer, ...], sender: MemberId) -> Counter[MemberId]:
    return Counter({t.recipient: int(t.amount_cents) for t in plan if t.sender == sender})


def count_trials(balances: tuple[int, ...], tie: Totals, shorter: Totals) -> None:
    ledger = receipt(balances)
    plan = explore(ledger).suggested_payments
    original_pairs = {(leg.sender, leg.recipient): int(leg.amount_cents) for leg in plan}
    for suggestion in plan:
        sender, recipient = suggestion.sender, suggestion.recipient
        for paid in range(1000, suggestion.amount_cents, 1000):
            first = RecordPayment(
                PaymentId("installment"), day, sender, recipient, PositiveCents(paid)
            )
            after = explore(ledger.with_change(first, by=sender, recorded_at=stamp))
            fresh = after.suggested_payments
            old_amounts = by_recipient(plan, sender)
            old_amounts[recipient] -= paid
            fresh_amounts = by_recipient(fresh, sender)
            assert old_amounts.total() == fresh_amounts.total() == -after.balances_cents[sender]
            # All refreshed instructions would settle. Substituting this one
            # sender's old list overpays each recipient by its positive difference.
            surplus = old_amounts - fresh_amounts
            assert surplus.total() == (fresh_amounts - old_amounts).total()
            assert len(plan) - len(fresh) in (0, 1)
            if fresh_amounts[recipient]:
                # Adding the installment to this pair in either plan preserves
                # its sorted position, hence also the comparison of the plans.
                remaining = dict(original_pairs)
                remaining[sender, recipient] -= paid
                assert remaining == {(leg.sender, leg.recipient): leg.amount_cents for leg in fresh}
            if len(fresh) < len(plan):
                # Otherwise adding the installment back to this same edge
                # would give the initial ledger a plan shorter than its minimum.
                assert fresh_amounts[recipient] == 0
                assert surplus[recipient] == suggestion.amount_cents - paid
            totals = tie if len(fresh) == len(plan) else shorter
            totals.add(surplus)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("size", type=int)
    parser.add_argument("limit", type=int)
    parser.add_argument("--sample", type=int)
    args = parser.parse_args()
    if args.size < 4 or args.limit < 2 or (args.sample is not None and args.sample < 1):
        parser.error("Use at least four people, a limit of at least two, and a positive sample.")
    tie, shorter = Totals(), Totals()
    groups = 0
    for balances in states(args.size, args.limit, args.sample):
        count_trials(balances, tie, shorter)
        groups += 1
    print(f"members={args.size} limit={args.limit} groups={groups} sample={args.sample}")
    print("Old remainder equally short", tie)
    print("Refreshed plan shorter", shorter)


if __name__ == "__main__":
    main()
