"""Compare confirmed balances with a hypothetical snapshot in which a bank transfer clears.

From spec run python -m exploration.experiments.pending_transfer 4 4.
Each nonzero member owes or is due $10 through the limit, in $10 steps.
For each debtor-creditor pair test hypothetical payments in $10 increments
through $10 above the larger balance. The starting ledger stays confirmed.
Count projected transfers sent by someone who is currently a creditor or
received by someone who is currently a debtor. The categories refer to
the current confirmed balance. They do not estimate household behavior.
"""

import argparse
from dataclasses import dataclass

from exploration.experiments.full_payment_grid import day, receipt, stamp, states
from tabacus_rules import MemberId, PaymentId, PositiveCents, RecordPayment, explore


@dataclass
class Counts:
    trials: int = 0
    crossing: int = 0
    two_distinct_legs: int = 0
    largest_premature_cents: int = 0


def inspect(units: tuple[int, ...], counts: dict[str, Counts], replay: bool = False) -> None:
    ledger = receipt(units)
    signed = {MemberId(i): 1000 * v for i, v in enumerate(units, 1)}
    for sender, debt in signed.items():
        if debt >= 0:
            continue
        for recipient, credit in signed.items():
            if credit <= 0:
                continue
            for amount in range(1000, max(-debt, credit) + 1001, 1000):
                hypothetical = RecordPayment(
                    PaymentId("if-cleared"), day, sender, recipient, PositiveCents(amount)
                )
                after = ledger.with_change(hypothetical, by=sender, recorded_at=stamp)
                predicted = explore(after).suggested_payments
                premature = [
                    t for t in predicted if signed[t.sender] > 0 or signed[t.recipient] < 0
                ]
                sender_over = max(0, amount + debt)
                recipient_over = max(0, amount - credit)
                overlap = sum(
                    t.amount_cents
                    for t in predicted
                    if t.sender == recipient and t.recipient == sender
                )
                exposure = sum(t.amount_cents for t in premature)
                assert exposure == sender_over + recipient_over - overlap
                kind = (
                    "both"
                    if sender_over and recipient_over
                    else "sender"
                    if sender_over
                    else "recipient"
                    if recipient_over
                    else "neither"
                )
                stats = counts[kind]
                stats.trials += 1
                stats.crossing += int(bool(premature))
                stats.two_distinct_legs += int(len(premature) >= 2)
                stats.largest_premature_cents = max(stats.largest_premature_cents, exposure)
                assert bool(premature) == bool(sender_over or recipient_over)
                if replay:
                    confirmed = ledger
                    for i, t in enumerate(predicted):
                        cleared = RecordPayment(
                            PaymentId(str(i)), day, t.sender, t.recipient, t.amount_cents
                        )
                        confirmed = confirmed.with_change(cleared, by=t.sender, recorded_at=stamp)
                    due = explore(confirmed).suggested_payments
                    assert len(due) == 1 and (
                        due[0].sender,
                        due[0].recipient,
                        due[0].amount_cents,
                    ) == (sender, recipient, amount)
                    assert not explore(
                        confirmed.with_change(hypothetical, by=sender, recorded_at=stamp)
                    ).suggested_payments


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("members", type=int)
    p.add_argument("limit", type=int)
    p.add_argument("--sample", type=int)
    p.add_argument(
        "--replay",
        action="store_true",
        help="Execute all conditional suggestions in the original ledger too.",
    )
    a = p.parse_args()
    if (
        a.members < 4
        or a.limit < 1
        or (a.members % 2 and a.limit == 1)
        or (a.sample is not None and a.sample < 1)
    ):
        p.error("Use at least four members and bounds permitting a balanced signed group.")
    counts = {k: Counts() for k in ("neither", "sender", "recipient", "both")}
    groups = 0
    for u in states(a.members, a.limit, a.sample):
        inspect(u, counts, a.replay)
        groups += 1
    print("Groups", groups, "output by exceeded capacity", counts, flush=True)


if __name__ == "__main__":
    main()
