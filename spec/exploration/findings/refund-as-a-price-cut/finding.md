+++
kind = "coverage"
example = "bowling.one_recipient"
control = "bowling.two_recipients"
+++

# Zeroing a refunded bill can make Leo look like he owes $10 back

The bowling alley returns both players’ money to Maya. If she zeroes
the bill and sends Leo his $10, the ledger asks Leo to return it.

## Story

Maya and Leo paid $10 each. The alley returns $20 to Maya alone.
Zeroing the charge and both contributions shows both settled before
Leo gets his money.

## Rule

The [full refund example](../../../design/rules-of-engagement.md#expense)
gives Maya a net contribution of −$10 and Leo a contribution of $10.
Both shares are zero. After Maya pays Leo, both should be settled.

## Comparison

The [replays](cases.py) test where a price edit stops working.

| Refund | What the price edit shows |
| --- | --- |
| $10 to each original card | Both settle correctly. |
| $10 to Maya alone | Maya can reduce her contribution to zero. One cent more would require a rejected negative amount. |
| $15 to Maya after settlement of a different $20 bill | All 501 allocations of the remaining $5 reverse the payment direction. Maya should pay Leo $7.50. |

In [`returns.apart`](notes.md), two refunds to the opposite cards
reverse two $30 instructions. In one Circle those errors cancel.

## Limit

The [accepted zero-cost story](../../../scenarios/expenses/test_totals.py)
has no earlier contributions. The model and Casebook support price
edits but cannot record the refund recipient. The written refund
outcome remains untested as a native operation.
