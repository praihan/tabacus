# Which comparison fails?

## 2026-12-20 · Research · Two dinners with the same four friends

For each isolated test we ranked IDs by their decimal text at one
decision point, ran the normal calculation with those ranks and
mapped them back to the original IDs. We sorted the resulting lists
in numeric order, so a failure required different transfers.

All 40 accepted stories passed all four tests. Among 134 previous
research stories none caught any of the three settlement errors.
Only `shirts.cy_first` caught the rounding error.

| Order changed | First failure in `dinner.ten` |
| --- | --- |
| Both senders and recipients | Step 7, first dinner plan |
| Senders only | Step 7, first dinner plan |
| Rounding ties only | Step 10, revised shares |
| Recipients only | Step 24, second dinner plan |

The corrected $400.01 expense separates the decisions. Once the odd
cent is allocated, the two different balances on each side force
the pairs. Both $400 expenses have tied balances instead.

## 2026-12-20 · Research · One payer and eleven reimbursements

A [twelve-member group](../../../design/groups.md#participation)
can have eleven payments to one member. I tried limiting a
[settlement plan](../../../design/settlement.md#plans) to its
first ten suggestions. All 40 accepted and 210 earlier research
stories passed. Step 6 caught the missing $8.33 even with the
correct balances. After Bo pays, the shorter list fits that limit.

Taking only the first ten diners when saving the expense also passed
those stories. Step 2 caught ten $10 shares with Kim and Lee missing.
The model returns the full split and plan. These experiments do not
establish how much of a list an app would display.
