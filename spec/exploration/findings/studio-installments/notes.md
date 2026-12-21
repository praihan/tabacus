## 2026-12-20 · Research · Counting both directions

The examples cross two payment histories with two corrections.

| History | Correct the split | Correct the charge |
| --- | --- | --- |
| Jo sends $60 and $40 | `studio.share_after_installments` | `studio.price_after_installments` |
| Jo sends $120 and Maya returns $20 | `studio.share_after_return` | `studio.price_after_return` |

Two payments move $100 or $140 respectively. Either way Jo has
sent $100 more than she received. With the corrected agreement
Maya paid $200 and owes a share of $120. With the corrected charge
Maya paid $160 and owes a share of $80. In each case she advanced
$80 for Jo.

For each type of correction I tried three errors during recalculation.
I kept only the first or only the last transfer per sender and
recipient. I also tried omitting a return by the original cardholder
when money had previously moved in the other direction. All 40
accepted stories passed each trial. Each of the four stories caught
at least one error that the other three missed.

I also applied the last-payment shortcut without waiting for a
correction. The accepted `payments.two_identical_amounts` caught it.
Omitting returns from the outset failed `payments.rent_overpayment`.
The gap concerns recalculation after the ledger has settled.
