# Restoring an earlier total

## 2026-12-17 · Research · One or two names on a zero charge

Maya and Jo each paid $40. They mistook the bill for a duplicate and
edited it to zero without a refund. This simulates neither deletion nor
undo. An independent agent expected settlement on restoration but
flagged the risk of crediting both slips to Maya.

The [replays](cases.py) and public API agree. Restoring only the price
uses the current payer list. Keeping Maya alone credits her $80. With
both names the edit fails and both $0 rows remain. Restoring both
contributions with the price recovers settlement.

## 2026-12-17 · Research · Three payers and a fourth member

On restoring a settled bill, each omitted payer loses exactly their
original contribution. The sole remaining name collects those amounts
even if that person paid nothing.

We tried every positive three-way division of 99, 100 and 101 units,
once in cents and once in dollars, among A, B and C. D paid nothing.
We split the cost equally among all four, assigned it all to D, or
used a named agreement of 3:3:1 among A to C or 1:2:3:4 among all four.
We used the original suggestions as real payments and entered them
either before or after zeroing the receipt. On the zeroed receipt
we tried all 15 nonempty subsets of members as payers, each at $0.

Across all 3,492,960 histories, restoring only the total was rejected
in the 2,561,504 with multiple names. In the other 931,456 it credited
the sole member, including 232,864 times when that was D. Restoring
both the total and the original contributions always recovered the
original expense and settled balances, preserving the recorded payments.
This assumes the original card slips and reimbursements were genuine.
