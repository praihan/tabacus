# Research notes for `uneven-payment-workload`

2026-12-13

## What a workload tie-break would change

Among 1,078 groups with two equal debts through $120 each and three
positive advances in $10 steps, 660 could reduce the busier buyer's sends.
Recomputing that alternative after each payment changed another instruction
in 660 of 4,114 possible first payments. In the lunch example 18 of 24
orders gave two sends each. In the other six Ana still sent three payments.
[Workload comparison](../../experiments/workload_refresh.py)

Choosing a first payment is no general workaround. Two $80 buyers reimbursed
seven shoppers owed $20, $60, $20, $10, $20, $10 and $20 in ID order.
All 14 openings that paid one shopper in full ended with a 2–5 or 5–2 split
when everyone followed the refreshed list. Ana paying the suggested $60
and then picking the first $10 shopper herself yielded 3–4 in seven transfers.

In a separate [ordered table comparison](../../experiments/workload_tables.py)
with three buyers and three shoppers through $180, 6,588 of 70,584 starting
plans could lower peak sends without raising peak receipts. Both minima
were jointly feasible in every group on that grid.
[Fewer sends, more receipts](../fewer-sends-more-receipts/finding.md)
shows where that stops holding.
