"""Measure forwarding when the partial payer finishes the original instructions.

Run from spec with python -m exploration.experiments.scheduled_grid 5 4.
Use 4 8 --debtors 2 to reproduce the two-sender comparison in 002.
Try every $10 installment up to and including the full suggestion. The installment
payer finishes their OLD list minus the installment. Everyone else pays the
refreshed list. Count what original creditors would then have to forward.
Count another sender changing recipients separately from money forwarded.
Each installment starts a new trial. Timing and bank schedules are assumptions.
"""

import argparse
from collections import Counter
from dataclasses import asdict, dataclass

from exploration.experiments._balances import day, receipt, stamp, states
from tabacus_rules import MemberId, PaymentId, PositiveCents, RecordPayment, Transfer, explore

from ._result import Result, show


@dataclass
class Totals:
    trials: int = 0
    other_recipients_changed: int = 0
    forwarding: int = 0
    forwarding_without_recipient_change: int = 0
    multiple_forwarders: int = 0
    largest_forward_cents: int = 0

    def add(self, surplus: Counter[MemberId], changed: bool) -> None:
        self.trials += 1
        self.other_recipients_changed += int(changed)
        self.forwarding_without_recipient_change += int(bool(surplus) and not changed)
        self.forwarding += int(bool(surplus))
        self.multiple_forwarders += int(len(surplus) > 1)
        self.largest_forward_cents = max(self.largest_forward_cents, surplus.total())


def by_recipient(plan: tuple[Transfer, ...], sender: MemberId) -> Counter[MemberId]:
    return Counter({t.recipient: int(t.amount_cents) for t in plan if t.sender == sender})


def count_trials(balances: tuple[int, ...], tie: Totals, shorter: Totals, full: Totals) -> None:
    """Separate changes in the other senders' destinations from changes in amounts.

    Paying the full amount is a control. A shorter list after a partial
    payment means something stronger, as the original payment is unfinished.
    """
    ledger = receipt(balances)
    plan = explore(ledger).suggested_payments
    original_pairs = {(leg.sender, leg.recipient): int(leg.amount_cents) for leg in plan}
    for suggestion in plan:
        sender, recipient = suggestion.sender, suggestion.recipient
        peers = {(a, b) for a, b in original_pairs if a != sender}
        for paid in range(1000, suggestion.amount_cents + 1, 1000):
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
            changed = peers != {(t.sender, t.recipient) for t in fresh if t.sender != sender}
            if paid == suggestion.amount_cents:
                full.add(surplus, changed)
                continue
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
            totals.add(surplus, changed)


def search(size: int, limit: int, sample: int | None = None, debtors: int | None = None) -> Result:
    tie, shorter, full = Totals(), Totals(), Totals()
    groups = 0
    for balances in states(size, limit, sample):
        if debtors is not None and any((v < 0) != (i < debtors) for i, v in enumerate(balances)):
            continue
        count_trials(balances, tie, shorter, full)
        groups += 1
    return Result(
        "scheduled_grid",
        {"members": size, "limit": limit, "sample": sample, "debtors": debtors, "unit_cents": 1000},
        "installments",
        {
            "groups": groups,
            "installments": tie.trials + shorter.trials,
            "full": asdict(full),
            "equally_short": asdict(tie),
            "shorter": asdict(shorter),
        },
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("size", type=int)
    parser.add_argument("limit", type=int)
    parser.add_argument("--sample", type=int)
    parser.add_argument(
        "--debtors", type=int, help="Restrict the first N IDs to debtors and the rest to creditors."
    )
    args = parser.parse_args()
    if args.size < 4 or args.limit < 2 or (args.sample is not None and args.sample < 1):
        parser.error("Use at least four people, a limit of at least two, and a positive sample.")
    if args.debtors is not None and not 2 <= args.debtors <= args.size - 2:
        parser.error("Leave at least two members on each side.")
    show(search(args.size, args.limit, args.sample, args.debtors))


if __name__ == "__main__":
    main()
