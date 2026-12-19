+++
kind = "coverage"
example = "booth.advances"
control = "booth.fee"
+++

# The fifth advance changes every suggested return

The first four advances could go straight back to their senders.
After Eli sends $20, every suggested return goes to a different seller.

## Story

Five sellers contribute $90 for a market booth. Three organizers cover
the fee with $20, $40 and $30 on their cards. Everyone records their
part at noon. The same six entries can arrive in different orders.

| Organizer | Received from sellers | Suggested returns before the fee appears |
| --- | --- | --- |
| Flo | Dev $20 | Bo $10 and Cy $10 |
| Gus | Ana $30 and Bo $10 | Dev $20 and Eli $20 |
| Hal | Cy $10 and Eli $20 | Ana $30 |

## Expectation

Given just the advances and a hypothetical cancellation, an independent
agent expected each organizer to refund their own contributors. It
pointed out that returning money to other contributors could also
take five payments.

## Rule

[Settlement](../../../design/rules-of-engagement.md#balances-and-settlement-suggestions)
compares sender IDs first. Reversing the balances preserves the fewest
possible payments. It changes whose IDs come first in the comparison.

## Comparison

The [replays](cases.py) check the four original returns and the new
list after Eli pays. Recording the fee first reverses every balance
and selects the actual advances. Both orders end settled.

[Solving backwards](notes.md) passes all 40 accepted stories, including
the [settlement checks](../../../scenarios/settlement/test_plans.py),
but fails both replays.

## Limit

The suggested returns describe an incomplete ledger. Nobody acts on
them. No booth cancellation or merchant refund is needed for either
replay.
