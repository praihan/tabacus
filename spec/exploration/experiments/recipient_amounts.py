"""Find all amounts a chosen pair can exchange without increasing the minimum transfer count.

From spec run python -m exploration.experiments.recipient_amounts for the
actual produce purchase and every positive cent through $30. Add two
arguments, e.g. 5 5, for every labeled balance grid up to $50 in $10
increments. For the grid count pairs with multiple compatible amounts,
including ones with an incompatible whole $10 step between such amounts.

Every positive transfer in a shortest plan is an exact difference between
sums of member balances. The support graph has no cycle, since moving
cash around a cycle until an edge disappears would reduce its size.
Cut a transfer out of its tree. The net balance on either resulting side
has magnitude equal to that transfer. Thus when every balance is a
multiple of $10, no other cent amounts can occur in any shortest plan.
This is a necessary condition. The search checks each candidate by fixing
the payment and independently minimizing the count for the remainder.
"""

import argparse
from collections import Counter

from exploration.experiments._balances import after, day, receipt, stamp, states
from exploration.experiments._settlement import settlement
from tabacus_rules import MemberId, PaymentId, PositiveCents, RecordPayment, explore

from ._result import Result, show


def named_case() -> Result:
    start = receipt((-4, -4, 3, 5))
    installment = RecordPayment(
        PaymentId("bo-installment"), day, MemberId(2), MemberId(4), PositiveCents(2000)
    )
    live = start.with_change(installment, by=MemberId(2), recorded_at=stamp)
    minimum = len(explore(live).suggested_payments)
    totals: Counter[int] = Counter()
    optimal = []
    for cents in range(1, 3001):
        paid = RecordPayment(
            PaymentId("ana-chooses"), day, MemberId(1), MemberId(3), PositiveCents(cents)
        )
        snapshot = live.with_change(paid, by=MemberId(1), recorded_at=stamp)
        cost = 1 + len(explore(snapshot).suggested_payments)
        totals[cost] += 1
        if cost == minimum:
            optimal.append(cents)
    assert optimal == [1000, 3000] and totals == {3: 2, 4: 2998}
    return Result(
        "recipient_amounts",
        {"case": "produce", "unit_cents": 1, "limit": 3000},
        "amounts",
        {"amounts": totals.total(), "compatible_cents": optimal, "by_transfer_count": dict(totals)},
    )


def grid(members: int, limit: int) -> Result:
    counts: Counter[str] = Counter(at_least_one=0, multiple=0, gapped=0)
    maximum = 0
    example = None
    for balances in states(members, limit, None):
        counts["groups"] += 1
        length = settlement(balances)[0]
        for i, debt in enumerate(balances, 1):
            if debt >= 0:
                continue
            for j, credit in enumerate(balances, 1):
                if credit <= 0:
                    continue
                counts["pairs"] += 1
                choices = [
                    x
                    for x in range(1, 1 + min(-debt, credit))
                    if 1 + settlement(after(balances, (i, j, x)))[0] == length
                ]
                if choices:
                    counts["at_least_one"] += 1
                if len(choices) > 1:
                    counts["multiple"] += 1
                    if len(choices) < choices[-1] - choices[0] + 1:
                        counts["gapped"] += 1
                if len(choices) > maximum:
                    maximum = len(choices)
                    example = (balances, i, j, choices)
    return Result(
        "recipient_amounts",
        {"members": members, "limit": limit, "unit_cents": 1000},
        "pairs",
        dict(counts, maximum=maximum),
        example,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("members", type=int, nargs="?")
    p.add_argument("limit", type=int, nargs="?")
    args = p.parse_args()
    if args.members is None:
        show(named_case())
    elif (
        args.members < 4
        or args.limit is None
        or args.limit < 1
        or (args.members % 2 and args.limit == 1)
    ):
        p.error("Supply at least four members and a positive limit with balanced inputs.")
    else:
        show(grid(args.members, args.limit))
