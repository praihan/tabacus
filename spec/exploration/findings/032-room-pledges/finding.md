+++
areas = ["expenses", "splits", "payments"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "party.smaller_pizza_after_return", event = 9, member_id = 2 }
control = { story_id = "party.smaller_pizza_before_return", event = 8, member_id = 2 }
+++

# A lower room price changes who gets $20 back

Maya pledges the first $60 of a room. Jo offers the next $60, with any remainder for
pizza. Both send Leo $60. The room drops from $120 to $80.

## Expectation

With $40 of pizza the model expected $60 and $20 room shares and no further payment.

## Rule

Correcting the total rescales the saved equal weights.
[Expenses](../../../tabacus-rules-of-engagement.md#expense)

## Comparison

With $20 of pizza on Jo, equal room shares return $20 to Maya. Priority shares return
it to Jo. If Maya already collected, she must forward $20 to Jo. [Replays](cases.py)

## Limit

A 3-to-1 split expresses this priority at $80. The next price change needs another
check.

## Takeaway

Equal weights rescale with the price. They cannot preserve who promised to cover the
first $60.
