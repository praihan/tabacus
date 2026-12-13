"""Check whether receipt subtotals can differ when the two extreme layouts agree.

From spec run python -m exploration.experiments.receipt_subtotals 2,1 8.
The first output replays the $14.98 lunch ingredients in Casebook. The grid
checks every ordered list of residues modulo the total share weight, with
the requested number of lines. It keeps baskets where the whole-ticket and
fully itemized shares agree for every person. It measures the last listed
member's attainable share for every contiguous grouping of those lines.

Adding a multiple of the total weight to any price adds a fixed whole-cent
amount to each person's share in every grouping. Residues therefore cover
all positive prices for this comparison. Counts are not purchase frequencies.
"""

import argparse
from itertools import accumulate, product

from casebook import Steps, cents, circle, day, expect, group, instant, member, scenario, transfer
from casebook.execution import run
from casebook.reporting import render_failure
from exploration.experiments.full_payment_grid import day as bill_day
from exploration.experiments.full_payment_grid import stamp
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


def lunch_receipts() -> None:
    maya, jo = member("Maya", id=1), member("Jo", id=2)
    start = circle("Lunch portions", members=(maya, jo))
    for charges, expected in (
        ((1498,), 499),
        ((499, 499, 500), 499),
        ((998, 500), 500),
        ((499, 999), 499),
    ):

        @scenario(id="portions.subtotal", start=start)
        def layout(charges: tuple[int, ...] = charges, expected: int = expected) -> Steps:
            """Jo's one-third share follows the receipt layout."""
            for index, charge in enumerate(charges):
                yield maya.pays_for(
                    str(index), cents(charge), on=day("2026-12-12"), split={maya: 2, jo: 1}
                ).recorded_by(maya, at=instant("2026-12-12 12:00Z"))
            yield expect(group).suggests(transfer(jo, maya, cents(expected)))

        first, second = run(layout), run(layout)
        if not first.passed:
            raise AssertionError(render_failure(first))
        assert first == second
        print("Receipt charges in cents", charges, "Jo owes", expected)


def allocations(weights: tuple[int, ...], lines: int) -> list[tuple[int, ...]]:
    ids = tuple(map(MemberId, range(1, len(weights) + 1)))
    ledger = Circle.create("Parts", {m: str(m) for m in ids})
    shares = SplitWeights({m: ShareWeight(w) for m, w in zip(ids, weights, strict=True)})
    period = sum(weights)
    rows = []
    for price in range(lines * (period - 1) + period + 1):
        bill = AddExpense(ExpenseId("receipt"), bill_day, NonNegativeCents(price), ids[0], shares)
        observed = explore(ledger.with_change(bill, by=ids[0], recorded_at=stamp)).expenses[
            bill.expense_id
        ]
        row = tuple(observed.shares_cents[m] for m in ids)
        if price >= period:
            assert row == tuple(x + w for x, w in zip(rows[price - period], weights, strict=True))
        rows.append(row)
    return rows


def limits(prices: tuple[int, ...], share: list[int]) -> tuple[int, int]:
    prefix = tuple(accumulate(prices, initial=0))
    lowest, highest = [0], [0]
    for end in range(1, len(prefix)):
        # Every grouping ends with exactly one of these possible last blocks.
        last = [share[prefix[end] - prefix[start]] for start in range(end)]
        lowest.append(min(x + y for x, y in zip(lowest, last, strict=True)))
        highest.append(max(x + y for x, y in zip(highest, last, strict=True)))
    return lowest[-1], highest[-1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("weights")
    parser.add_argument("lines", type=int)
    args = parser.parse_args()
    weights = tuple(map(int, args.weights.split(",")))
    if len(weights) < 2 or min(weights) < 1 or args.lines < 1:
        parser.error("Use two or more positive weights and at least one line.")
    lunch_receipts()
    rows = allocations(weights, args.lines)
    selected = [row[-1] for row in rows]
    period = sum(weights)
    agree = changed = largest = 0
    for prices in product(range(period), repeat=args.lines):
        whole = rows[sum(prices)]
        individual = tuple(map(sum, zip(*(rows[p] for p in prices), strict=True)))
        if individual != whole:
            continue
        agree += 1
        lo, hi = limits(prices, selected)
        gap = max(whole[-1] - lo, hi - whole[-1])
        changed += int(gap > 0)
        largest = max(largest, gap)
    print(
        "Weights",
        weights,
        "lines",
        args.lines,
        "baskets",
        period**args.lines,
        "all shares agree at endpoints",
        agree,
        "last member can differ",
        changed,
        "largest difference from endpoint in cents",
        largest,
        flush=True,
    )


if __name__ == "__main__":
    main()
