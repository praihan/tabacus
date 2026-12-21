+++
kind = "coverage"
example = "studio.share_after_installments"
control = "studio.price_after_installments"
+++

# Jo should get $20 back after paying in two installments

Jo sends Maya $60 and then $40. Their studio ledger shows them
settled. A correction reduces Jo’s share to $80. Counting only
the first payment would ask Jo to pay $20 instead of collecting it.

## Story

Maya enters the studio rent as $200 shared equally. In one replay
Jo spots that she agreed to two days in five. In the other they
really did agree to halves, but Maya paid just $160.

## Rule

Correcting the [agreement](../../../design/splits.md#changes) or
[charge](../../../design/expenses.md#corrections) preserves the
[applied amount of every payment](../../../design/payments.md#recording).
In both stories Maya owes Jo $20.

## Comparison

The accepted stories check [two transfers to one person](../../../scenarios/payments/test_recording.py)
and [a correction after one payment](../../../scenarios/splits/test_corrections.py).
I simulated keeping just the first or last payment per directed pair
when recalculating balances after a correction. All 40 accepted
stories passed. The [installment stories](cases.py) caught the lost
payment even though both amounts remained in the history.

| Payments counted toward the corrected $80 share | Suggested payment |
| --- | --- |
| Both installments | Maya sends Jo $20 |
| Only the first $60 | Jo sends Maya $20 |
| Only the last $40 | Jo sends Maya $40 |

The [return cases](notes.md) start with Jo sending $120 and Maya
returning $20. The same two corrections each leave another $20 due
to Jo. Losing track of Maya’s return would double that amount.

## Limit

These are simulated mistakes. The model passes all four stories.
The price correction fixes a typo. The studio never sends anyone
money back.
