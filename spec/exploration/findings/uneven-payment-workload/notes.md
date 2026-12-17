# Research notes for `uneven-payment-workload`

2026-12-13

## What a workload tie-break would change

We compared the current rule with a hypothetical tie-break. Among
shortest plans, first minimize the busiest buyer’s sends, then apply
the usual ID and amount ordering. With two buyers, at most one shopper
can receive from both in a shortest plan. Two shared shoppers would form
a cycle that could be shortened. This lets us check every assignment
of whole advances plus at most one split.

For two equal debts through $120 each and three positive advances in
$10 steps, 660 of 1,078 groups could reduce the busier buyer’s sends.
Recomputing the alternative after one full payment changed another
instruction in 660 of 4,114 possible first payments. The alternative
counts only remaining work. In the lunch example, 18 of 24 orders gave
two sends each. In the other six Ana still sent three payments.

Choosing a first payment is no general workaround. Two $80 buyers reimbursed
seven shoppers owed $20, $60, $20, $10, $20, $10 and $20 in ID order.
All 14 openings that paid one shopper in full ended with a 2–5 or 5–2 split
when everyone followed the refreshed list. Ana paying the suggested $60
and then picking the first $10 shopper herself yielded 3–4 in seven transfers.

A separate check enumerated payment tables for three buyers and three
shoppers with bills through $180 in $10 steps. Rows represented buyers,
columns represented shoppers and each positive cell counted as one
transfer. Across distinct member orders, 6,588 of 70,584 starting plans
could lower peak sends without raising peak receipts or adding transfers.
Both minima were jointly feasible in every group on that grid.
[Fewer sends, more receipts](../fewer-sends-more-receipts/finding.md)
shows where that stops holding.
