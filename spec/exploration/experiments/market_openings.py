"""Follow the actual refreshed plan after every possible opening in the nine-person picnic.

Run from spec with python -m exploration.experiments.market_openings. Four
buyers have $50, $50, $50 and $70 to send. Five shoppers are due $20, $20,
$20, $90 and $70. A route where nobody handles more than two transfers
must use exactly eight transfers. Every such route is cycle-free, since
removing a cycle would give an impossible seven-transfer route under the
same caps. Amounts are therefore multiples of $10. Generate all such
tables, try each possible first leg and record each subsequent suggestion.
"""

from collections import Counter
from collections.abc import Iterator
from itertools import chain

from exploration.experiments.full_payment_grid import day, receipt, stamp
from exploration.experiments.workload_tables import rows
from tabacus_rules import Circle, MemberId, PaymentId, PositiveCents, RecordPayment, explore

type Leg = tuple[int, int, int]
type Plan = tuple[Leg, ...]
buyers, shoppers = (5, 5, 5, 7), (2, 2, 2, 9, 7)
buyer_ids, shopper_ids = (1, 2, 3, 8), (4, 5, 6, 7, 9)
initial = receipt((-5, -5, -5, 2, 2, 2, 9, -7, 7))


def capped_plans(index: int, credits: tuple[int, ...], receipts: tuple[int, ...]) -> Iterator[Plan]:
    if index == len(buyers):
        assert not any(credits)
        yield ()
        return
    for row in rows(buyers[index], credits):
        legs = tuple(
            (buyer_ids[index], person, amount)
            for person, amount in zip(shopper_ids, row, strict=True)
            if amount
        )
        if len(legs) > 2:
            continue
        incoming = tuple(n + int(a > 0) for n, a in zip(receipts, row, strict=True))
        if max(incoming) > 2:
            continue
        after = tuple(a - b for a, b in zip(credits, row, strict=True))
        for tail in capped_plans(index + 1, after, incoming):
            yield tuple(sorted((*legs, *tail)))


def record(ledger: Circle, leg: Leg, index: int) -> Circle:
    a, b, amount = leg
    transfer = RecordPayment(
        PaymentId(str(index)), day, MemberId(a), MemberId(b), PositiveCents(amount * 1000)
    )
    return ledger.with_change(transfer, by=MemberId(a), recorded_at=stamp)


def suggestions(ledger: Circle) -> Plan:
    return tuple(
        (t.sender, t.recipient, t.amount_cents // 1000) for t in explore(ledger).suggested_payments
    )


def workloads(route: Plan) -> tuple[int, int]:
    sent = Counter(a for a, _, _ in route)
    received = Counter(b for _, b, _ in route)
    return max(sent.values()), max(received.values())


def main() -> None:
    routes = list(capped_plans(0, shoppers, (0,) * len(shoppers)))
    openings = sorted(set(chain.from_iterable(routes)))
    result: Counter[tuple[int, int, int]] = Counter()
    for first in openings:
        after = record(initial, first, 0)
        rest = suggestions(after)
        for index, leg in enumerate(rest):
            assert suggestions(after) == rest[index:]
            after = record(after, leg, index + 1)
        assert all(value == 0 for value in explore(after).balances_cents.values())
        result[1 + len(rest), *workloads((first, *rest))] += 1
    direct = sum(any(a == 8 and b == 9 for a, b, _ in route) for route in routes)
    print(
        "Capped routes",
        len(routes),
        "include Hal paying Ida",
        direct,
        "distinct openings",
        len(openings),
    )
    print(
        "Finishing with suggestions: (total payments, busiest sender, busiest shopper)",
        dict(sorted(result.items())),
    )


if __name__ == "__main__":
    main()
