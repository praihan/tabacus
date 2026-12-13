"""Test when one deliberately chosen transfer can distribute the work more evenly.

Run from spec with python -m exploration.experiments.lunch_opening. Two
buyers owe $80 each and seven shoppers advanced $160 between them. Seven
payments are possible, so every shopper must receive their whole advance
in one go to match that count. Try every such opening in the actual
simulator, then follow all refreshed suggestions. Also try one ordinary
opening before the chosen transfer. All amounts are in $10 units.
"""

from collections import Counter

from exploration.experiments.full_payment_grid import day, receipt, stamp
from tabacus_rules import Circle, MemberId, PaymentId, PositiveCents, RecordPayment, explore

type Leg = tuple[int, int, int]
credits = (2, 6, 2, 1, 2, 1, 2)


def pay(ledger: Circle, leg: Leg, index: int) -> Circle:
    sender, recipient, units = leg
    payment = RecordPayment(
        PaymentId(str(index)),
        day,
        MemberId(sender),
        MemberId(recipient),
        PositiveCents(1000 * units),
    )
    return ledger.with_change(payment, by=MemberId(sender), recorded_at=stamp)


def finish(ledger: Circle, opening: tuple[Leg, ...]) -> tuple[int, int]:
    counts: Counter[int] = Counter()
    for index, leg in enumerate(opening):
        ledger = pay(ledger, leg, index)
        counts[leg[0]] += 1
    while suggestions := explore(ledger).suggested_payments:
        first = suggestions[0]
        assert first.amount_cents % 1000 == 0
        leg = first.sender, first.recipient, first.amount_cents // 1000
        ledger = pay(ledger, leg, counts.total())
        counts[first.sender] += 1
    assert all(value == 0 for value in explore(ledger).balances_cents.values())
    return counts[1], counts[2]


def main() -> None:
    ledger = receipt((-8, -8, *credits))
    original = finish(ledger, ())
    outcomes = Counter(
        finish(ledger, ((sender, recipient, amount),))
        for sender in (1, 2)
        for recipient, amount in enumerate(credits, 3)
    )
    assert sum(outcomes.values()) == 14
    assert all(sum(work) > 7 or max(work) > 4 for work in outcomes)
    # The $60 payment is suggested. After it, Ana chooses a $10 shopper payment herself.
    first: Leg = (1, 4, 6)
    second: Leg = (1, 6, 1)
    before = explore(ledger).suggested_payments
    after = explore(pay(ledger, first, 0)).suggested_payments
    assert any((leg.sender, leg.recipient, leg.amount_cents) == (1, 4, 6000) for leg in before)
    assert all((leg.sender, leg.recipient, leg.amount_cents) != (1, 6, 1000) for leg in after)
    chosen_second = finish(ledger, (first, second))
    assert original == (2, 5) and chosen_second == (3, 4)
    print("Current plan", original, "all one-transfer openings", dict(sorted(outcomes.items())))
    print("One suggested transfer before the chosen payment", chosen_second)


if __name__ == "__main__":
    main()
