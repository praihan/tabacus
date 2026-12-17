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

All 24 orders in the ticket story held. The [full-payment search](../../experiments/full_payment_grid.py)
also preserved the unpaid list for 584,736 individual payments in groups
of five through eight with signed balances of $10, $20 or $30, at least
two senders and two recipients. Each trial began from the original ledger.
