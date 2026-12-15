+++
priority = "routine"
areas = ["splits", "payments", "settlement"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "splits.removed_housemate_collects", event = 7, member_id = 3 }
control = { story_id = "splits.october_share_absorbs_september_payment", event = 7, member_id = 3 }
+++

# Jo owes Leo $10 after the household corrects September’s bill

Jo and Leo each paid Maya $40 for September electricity. The household removes Leo
from September’s $120 bill. He shares October’s $90 bill.

## Expectation

The model expected Maya to return Leo’s remaining $10.

## Rule

Correcting September leaves October’s agreement and both payments in place. All
balances are pooled. [Named
splits](../../../tabacus-rules-of-engagement.md#named-split-definition)

## Comparison

Jo now pays Leo $10 and Maya $40. At $120 for October, Leo uses his full credit and
collects nothing. [Replays](cases.py)

## Limit

Both bills belong to the same Circle.

## Takeaway

October absorbs $30 of Leo’s credit. The remaining $10 can come from someone he never
paid.
