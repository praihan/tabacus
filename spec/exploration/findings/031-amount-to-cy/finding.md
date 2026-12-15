+++
areas = ["payments", "settlement"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "produce.ana_sends_twenty", event = 3, member_id = 1 }
control = { story_id = "produce.ana_uses_refreshed_ten", event = 3, member_id = 1 }
+++

# Paying Cy $20 costs one more transfer than paying $10 or $30

Ana and Bo each order $40 of produce. Cy advances $30 and Dev $50. After Bo sends Dev
$20, Ana’s suggested payment to Cy falls from $30 to $10.

## Expectation

The model would pay $10 unless Ana had promised Cy $30.

## Rule

Each shortest plan allocates the whole debt. Feasible amounts for one transfer need
not form a continuous range.
[Settlement](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

## Comparison

Either $10 or $30 to Cy allows three transfers after Bo’s installment. Sending $20
takes four. [Replays](cases.py)

## Limit

The tested amounts apply to this balance pattern. A promise is external.

## Takeaway

Two amounts can both preserve the minimum payment count while an amount between them
adds a transfer.
