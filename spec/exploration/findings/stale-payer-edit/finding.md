+++
kind = "surprise"
example = "delivery.stale_payer_edit_after_amount"
control = "delivery.payer_edit_uses_current_total"
+++

# A payer correction can leave everyone settled with Cy still $20 short

Sending the old total with a payer correction silently undoes someone else’s price
correction.

## Story

Bo reimburses Maya $40 for half of an $80 receipt. The actual charge was $100 and Cy
paid it. Someone corrects the payer using the old total.

## Expectation

An independent agent expected both corrections to stand, leaving Maya owing Cy $90
and Bo owing Cy $10.

## Rule

A saved edit supplies a replacement charge. The earlier reimbursement remains. [Dates
and corrections](../../../design/rules-of-engagement.md#dates-and-corrections)

## Comparison

In the [delivery replays](cases.py), submitting $80 again overwrites
the $100 correction. Using the current price restores the missing $20.

The [cabin stories](notes.md) test the same risk for split corrections.
Maya and Jo each correct only their own nights from two to three.
The last complete submission wins. If both started from 2 / 2,
the last editor owes $120. Saving 3 / 3 settles both.

Even when Jo’s submitted timestamp is a microsecond earlier, her
last accepted correction stands. Sorting by timestamp instead would
reverse the payment and pass all 40 accepted stories.

## Limit

The story supplies a stale edit. The replay cannot establish what a form submits.
