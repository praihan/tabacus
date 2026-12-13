# When can one more payment help both sides?

Measured 2026-12-13 18:11 UTC in the checkout based on `800c619`.

A buyer’s workload counts outgoing transfers. A shopper’s workload counts
incoming reimbursements. Within the plans with the fewest transfers, find
the smallest possible maximum for each side separately. Then check whether
the same plan can achieve both. The final column counts groups where going
beyond the minimum number of transfers can make both limits achievable.

| Buyers | Shoppers | Through total bill | Groups | Limits conflict at the shortest length | Extra payments can meet both limits |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 4 | $600 | 4,998,458 | 23,942 | 0 |
| 3 | 5 | $460 | 2,436,709 | 1,488 | 0 |
| 3 | 6 | $400 | 1,509,851 | 354 | 0 |
| 4 | 4 | $420 | 2,006,810 | 3,370 | 0 |
| 4 | 5 | $350 | 1,101,877 | 4,351 | 230 |
| 4 | 6 | $310 | 586,681 | 1,259 | 3 |
| 5 | 5 | $300 | 580,462 | 920 | 78 |
| 5 | 6 | $280 | 409,504 | 964 | 42 |

Each row covers every total from the smallest possible through the stated
upper bound in $10 increments. Every participant owes or is due at least
$10. Allocations that differ only by permuting people on the same side
count once. Only finished totals are included.

Run `python -m exploration.experiments.workload_limits 4 5 22 --through`
from `spec/` for the four-buyer, five-shopper search through $220. Substitute
the row’s dimensions and upper bound in $10 units to reproduce it. The
search considers the fewest payments needed for each joint limit and can
certify when no number works. Independently enumerating whole-dollar-unit
payment tables checks the search on smaller cases.
[Search](workload_limits.py) · [Independent enumeration](workload_tables.py)

### Nine friends at the market

The first $220 four-buyer, five-shopper example where extra payments help
has $50, $50, $50 and $70 owed, with $20, $20, $20, $70 and $90 due. Seven
transfers settle the group. No seven-transfer plan keeps every person to
two. Eight can. One ordinary plan pays the $70 advance directly from the
$70 buyer. All 72 tables that keep everyone to two transfers omit that
pair. At these limits eight is also the maximum number of sends. Any
feasible table with a cycle could shed an edge and still meet the limits,
so all feasible tables are forests. Removing leaves shows that their
amounts must be multiples of $10. [Finding 019](../findings/019-market-receipts/finding.md)

### Largest extra count witnessed in these completed totals

A 4-buyer, 5-shopper group needs **1 additional payment**
to attain both individual optima. Its buyer amounts are $50, $50, $50, $70.
Its shopper advances are $20, $20, $20, $70, $90. A shortest plan has
7 transfers. Both caps together (2 sends and
2 receipts per person) need 8.
