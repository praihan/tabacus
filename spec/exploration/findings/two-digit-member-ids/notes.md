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
