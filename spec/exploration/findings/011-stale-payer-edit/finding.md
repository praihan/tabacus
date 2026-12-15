+++
areas = ["expenses", "groups", "settlement"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "delivery.stale_payer_edit_after_amount", event = 4, member_id = 3 }
control = { story_id = "delivery.payer_edit_uses_current_total", event = 4, member_id = 3 }
+++

# A payer correction can leave everyone settled with Cy still $20 short

Bo reimburses Maya $40 for half of an $80 receipt. The actual charge was $100 and Cy
paid it. Someone corrects the payer using the old total.

## Expectation

The model expected both corrections to stand, leaving Maya owing Cy $90 and Bo owing
Cy $10.

## Rule

A saved edit supplies a replacement charge. The earlier reimbursement remains. [Dates
and corrections](../../../tabacus-rules-of-engagement.md#dates-and-corrections)

## Comparison

Sending $80 again overwrites the $100 correction. Cy collects only $80. Using the
current total preserves the other $20. [Replays](cases.py)

## Limit

The story supplies a stale edit. The replay cannot establish what a form submits.

## Takeaway

Sending the old total with a payer correction silently undoes someone else’s price
correction.
