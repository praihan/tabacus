+++
kind = "surprise"
example = "outing.bus_first_eight_transfers"
control = "outing.four_whole_receipts"
+++

# Paying the bus ticket first can double the transfers needed to reimburse each card

Clearing net balances takes two transfers. Matching every card receipt also depends
on who can front the money.

## Story

Bo buys Ana’s $20 bus ticket, Cy covers Ana’s $30 admission, Dev covers Cy’s $20
admission and Ana pays for Dev’s $20 meal. Ana has $30 to start.

## Expectation

An independent agent predicted that Ana would pay Cy first and the group would
match the four receipts with four transfers.

## Rule

The planner clears net balances in two transfers.
[Settlement](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

## Comparison

Paying Bo first leaves only $10 to circulate, requiring eight transfers to match all
receipts. Paying Cy first allows four. [Replays](cases.py) · [Notes](notes.md)

## Limit

The cash limit and desire to reimburse each card are external preferences.
