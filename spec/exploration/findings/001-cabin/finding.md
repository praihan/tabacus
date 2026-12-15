+++
areas = ["expenses", "settlement"]
kind = "surprise"
expectation_source = "retrospective"
example = { story_id = "settlement.cabin.mixed_suggestions", event = 4, member_id = 3 }
control = { story_id = "settlement.cabin.original_suggestions", event = 4, member_id = 3 }
+++

# A one-cent edit can leave Cy forwarding $100

Four friends split a $400 cabin. Cy and Dev each paid $200. Ana sees “pay Cy $100”.
Dev adds a cent. Bo now sees “pay Cy $100”. Both send before either records it.

## Expectation

Looking back, the senders might expect just a penny left to settle.

## Rule

After the edit only swapping recipients settles the group in two transfers.
[Settlement](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

## Comparison

Mixing the two plans leaves Cy owing Dev $100 and Ana owing Dev a penny. Keeping both
original recipients leaves just the penny. [Replays](cases.py) · [Notes](notes.md)

## Limit

The ledger cannot tell who saw which plan or when the money moved.

## Takeaway

Keeping the old recipients after this edit takes an extra payment. A warning can only
help before money moves.
