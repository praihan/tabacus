+++
areas = ["payments", "settlement"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "bakery.both_keep_dev", event = 4, member_id = 1 }
control = { story_id = "bakery.bo_keeps_dev", event = 3, member_id = 1 }
+++

# Both pastry buyers can pay Dev only at the cost of an extra transfer

Bo and Cy each wrote down $10 to Dev for pastries. Ana then sends Eli $20 for part of
her cake. Dev is due $30 and Eli $10.

## Expectation

The model kept both written instructions and expected Ana to split her remaining $20.

## Rule

The shortest plan depends on which old instructions are used together.
[Settlement](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

## Comparison

Either pastry buyer can pay Dev in a three-transfer plan. If both do, Ana must make
two payments, bringing the count to four. [Replays](cases.py) · [Notes](notes.md)

## Limit

The count starts after Ana’s installment. All paths honor the same balances.

## Takeaway

Each earlier instruction fits a shortest plan on its own. Together they force Ana to
split her payment.
