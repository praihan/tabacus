# Research notes for `full-payment-settles-neither-member`

2026-12-13

## Why the unpaid list holds

A shortest direct plan cannot contain a cycle. Alternately adding and
subtracting money around a cycle until an edge vanishes would use fewer
transfers. A cycle-free plan can be executed by settling members with one
remaining edge first.

After any full suggestion is recorded, the rest of the original plan
still works. A shorter remainder would beat the starting minimum once
the paid transfer was added back. A better tie-break would also have won
before payment, since inserting the same transfer into two sorted lists
preserves their order. A repeated pair could be combined to beat the
minimum. This assumes no intervening changes.

All 24 orders in the ticket story held. A separate search covered
balanced groups of five through eight with at least two senders and two
recipients. Each member owed or was due $10, $20 or $30. Starting from
the original ledger each time, we recorded one full suggestion. All
584,736 payments preserved the remaining senders, recipients, amounts
and order.

## 2026-12-16 · Research · Five-member check

Repeating the five-member subset covered 600 ledgers and 1,820 payments.
None changed the unpaid list. This check assumes no intervening entry
and depends on the planner’s tie-break.
