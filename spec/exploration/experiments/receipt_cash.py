"""Find the minimum transfers to repay three cardholders after the bus ticket was repaid first.

Run from spec with python -m exploration.experiments.receipt_cash 12.
Ana has c units available, Cy and Dev have zero. Ana still needs to pay
Cy r+c, Cy needs to pay Dev r, and Dev needs to pay Ana r. All transfers
must follow those three directions and may be split into positive integer
units. Search every affordable amount. Compare the minimum number after
the bus transfer with 3*ceil(r/c)+1, and include zero cash as a control.
These constraints express the friends' preferences, outside the app.

After Bo is paid, only c units remain among the three people with open
receipts. Each individual transfer can therefore be at most c. The three
amounts r+c, r and r require at least 3*ceil(r/c)+1 transfers altogether.
Circulate c at a time around the three receipts until less than c of r
remains. Circulate that last portion and send the final c to Cy. This
attains the lower bound for any c>0, even when fractions of the search
unit are allowed. At c=0 no remaining transfer can start.
"""

import argparse
from collections import deque


def minimum(round_trip: int, cash: int) -> int | None:
    if round_trip < 1 or cash < 0:
        raise ValueError("Use a positive receipt and nonnegative available cash.")
    due = (round_trip + cash, round_trip, round_trip)
    queue = deque([((0, 0, 0), 0)])
    seen = {(0, 0, 0)}
    while queue:
        paid, count = queue.popleft()
        if paid == due:
            return count
        a, b, d = paid
        available = (cash - a + d, a - b, b - d)
        for index, (balance, amount, sent) in enumerate(zip(available, due, paid, strict=True)):
            for addition in range(1, min(balance, amount - sent) + 1):
                changed = list(paid)
                changed[index] += addition
                nxt = (changed[0], changed[1], changed[2])
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append((nxt, count + 1))
    return None


def inspect(limit: int) -> None:
    checks = 0
    for r in range(1, limit + 1):
        for c in range(limit + 1):
            observed = minimum(r, c)
            expected = 3 * ((r + c - 1) // c) + 1 if c else None
            assert observed == expected, (r, c, observed, expected)
            checks += 1
    print("Receipt and cash combinations checked", checks)
    print(
        "After the $20 bus transfer, $10 left and $20 round trip:",
        minimum(20, 10),
        "further transfers",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("limit", type=int)
    args = p.parse_args()
    if args.limit < 1:
        p.error("Use a positive limit.")
    inspect(args.limit)
