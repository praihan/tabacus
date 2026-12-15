+++
areas = ["expenses", "payments", "settlement"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "outing.bus_first_eight_transfers", event = 5, member_id = 1 }
control = { story_id = "outing.four_whole_receipts", event = 5, member_id = 1 }
+++

# Paying the bus ticket first can double the transfers needed to reimburse each card

Bo buys Ana’s $20 bus ticket, Cy covers Ana’s $30 admission, Dev covers Cy’s $20
admission and Ana pays for Dev’s $20 meal. Ana has $30 to start.

## Expectation

The model paid Cy first and matched the four receipts with four transfers.

## Rule

The planner clears net balances in two transfers.
[Settlement](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

## Comparison

Paying Bo first leaves only $10 to circulate, requiring eight transfers to match all
receipts. Paying Cy first allows four. [Replays](cases.py) · [Notes](notes.md)

## Limit

The cash limit and desire to reimburse each card are external preferences.

## Takeaway

Clearing net balances takes two transfers. Matching every card receipt also depends
on who can front the money.
