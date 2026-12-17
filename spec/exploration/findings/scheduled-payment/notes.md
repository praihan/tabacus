# Research notes for `scheduled-payment`

2026-12-13

## What a changed instruction can cost

An installment leaves the old plan feasible after reducing the amount.
Adding the installment back to any new plan costs at most one transfer.
If the original pair still appears, increasing that leg in both plans
preserves the count and tie-break. The old plan must therefore win with
only that amount reduced.

If the new plan is shorter, it must drop that pair. When this sender alone
finishes the old list, the former recipient must forward exactly the unpaid
part of that leg. Even an equally short plan can cause forwarding.

We tested 344 balanced groups with two senders followed by two recipients
in ID order. Balances ranged from $10 to $80 in $10 steps. For each
suggestion we tried each partial payment in $10 steps. The payer
finished the original list less the installment while the other sender
followed the refreshed list. A recipient who collected too much had
to forward the excess.

Of 2,184 installments, 350 changed the other sender’s recipients. Another
70 kept those recipients and still caused forwarding because the amounts
changed.

For example, both senders owe $70. Cy is due
$60 and Dev $80. Bo sends Dev $20. Ana's $60 to Cy and $10 to Dev become
$10 to Cy and $60 to Dev. If Bo sends Dev the other $50 as planned while
Ana follows the update, Dev has to forward $50 to Cy.

The wider seven-person search through $40 found 12,740 equally short
trials with multiple people forwarding money. Timing is assumed. Counts
describe the grids only.
