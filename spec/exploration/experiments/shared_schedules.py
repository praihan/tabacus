"""Two debtors schedule individually feasible transfers to the same creditor.

From spec run python -m exploration.experiments.shared_schedules 5 3 --replay.
Each ordered balance vector has at least two debtors and two creditors. For
each pair of distinct debtors and one original creditor, test every pair of
positive $10 installments that fits each sender and that creditor in isolation.
The two bank transfers are separate and may clear in either order. Count when
together they turn the creditor into a sender, how often that person needs
multiple outgoing transfers, and what happens if all projected suggestions
are acted upon before zero, one or both bank transfers clear.
"""

import argparse
from dataclasses import dataclass
from itertools import combinations

from exploration.experiments.full_payment_grid import day, receipt, stamp, states
from tabacus_rules import Circle, MemberId, PaymentId, PositiveCents, RecordPayment, explore


@dataclass
class Totals:
    groups: int = 0
    pairs: int = 0
    overflow: int = 0
    multiple: int = 0
    highest_number: int = 0
    largest_cents: int = 0


def record(ledger: Circle, sender: MemberId, recipient: MemberId, amount: int, key: str) -> Circle:
    transfer = RecordPayment(PaymentId(key), day, sender, recipient, PositiveCents(amount))
    return ledger.with_change(transfer, by=sender, recorded_at=stamp)


def compare(units: tuple[int, ...], stats: Totals, replay: bool) -> None:
    ledger = receipt(units)
    signed = {MemberId(i): 1000 * v for i, v in enumerate(units, 1)}
    owes = [m for m, v in signed.items() if v < 0]
    stats.groups += 1
    for first, second in combinations(owes, 2):
        for receiver, credit in signed.items():
            if credit <= 0:
                continue
            for a in range(1000, min(-signed[first], credit) + 1, 1000):
                partial = record(ledger, first, receiver, a, "first")
                for b in range(1000, min(-signed[second], credit) + 1, 1000):
                    both = record(partial, second, receiver, b, "second")
                    suggested = explore(both).suggested_payments
                    onward = [leg for leg in suggested if leg.sender == receiver]
                    excess = max(a + b - credit, 0)
                    assert sum(t.amount_cents for t in onward) == excess
                    assert all(signed[t.recipient] > 0 for t in suggested)
                    assert all(signed[t.sender] < 0 or t.sender == receiver for t in suggested)
                    stats.pairs += 1
                    stats.overflow += int(excess > 0)
                    stats.multiple += int(len(onward) > 1)
                    stats.highest_number = max(stats.highest_number, len(onward))
                    stats.largest_cents = max(stats.largest_cents, excess)
                    if replay:
                        actual = ledger
                        for index, t in enumerate(suggested):
                            actual = record(
                                actual, t.sender, t.recipient, t.amount_cents, str(index)
                            )
                        due = explore(actual).balances_cents
                        assert all(
                            value == ({first: -a, second: -b, receiver: a + b}.get(m, 0))
                            for m, value in due.items()
                        )
                        for cleared, survivor, paid, missing in (
                            (first, second, a, b),
                            (second, first, b, a),
                        ):
                            one = record(actual, cleared, receiver, paid, "arrived")
                            (remaining,) = explore(one).suggested_payments
                            assert (
                                remaining.sender,
                                remaining.recipient,
                                remaining.amount_cents,
                            ) == (survivor, receiver, missing)
                            assert not explore(
                                record(one, survivor, receiver, missing, "finished")
                            ).suggested_payments


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("members", type=int)
    parser.add_argument("limit", type=int)
    parser.add_argument("--sample", type=int)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    if (
        args.members < 4
        or args.limit < 1
        or (args.limit == 1 and args.members % 2)
        or (args.sample is not None and args.sample < 1)
    ):
        parser.error(
            "Choose bounds permitting a balanced group with at least two members per side."
        )
    stats = Totals()
    for amounts in states(args.members, args.limit, args.sample):
        compare(amounts, stats, args.replay)
    print(stats, flush=True)


if __name__ == "__main__":
    main()
