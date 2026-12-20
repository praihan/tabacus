+++
kind = "surprise"
example = "dinner.full"
control = "dinner.part"
+++

# Four friends owe $50 each. Ana makes four of the seven payments.

Ana pays every cardholder if she follows the list. Bo, Cy and Dev
each pay just once. The friends could settle the same dinner in seven
payments with at most two transfers each.

## Story

Eight friends split a $400 dinner equally. Eli, Flo and Gus put $110
each on their cards. Hal covers $70. The four who paid the restaurant
need $60, $60, $60 and $20 back.

## Expectation

Before replay I expected the [tie-break](../../../design/settlement.md#ties)
to give Ana all four cardholders. Someone trying to save the group work
might reasonably think those four transfers were necessary.

## Rule

It takes [at least seven payments](../../../design/settlement.md#plans).
Each $60 credit needs at least two payments since no one owes more than
$50. Hal needs one. In seven payments each $60 card must get at least
$10 from each sender who pays it.

Ana has the lowest sender ID. She can pay every cardholder the smallest
possible amount, $10 to each of the first three and $20 to Hal. Skipping
a recipient or sending more would lose the tie. Changing the order of
the cardholders still gives the first sender all four transfers.

## Comparison

In both [replays](cases.py), Dev pays Gus first. Everyone then follows
the current suggestions. Only Dev’s first amount changes.

| Dev’s first payment | Transfers by Ana | Bo | Cy | Dev | Total moved |
| --- | ---: | ---: | ---: | ---: | ---: |
| Suggested $50 | 4 | 1 | 1 | 1 | $200 |
| $20 | 2 | 1 | 2 | 2 | $200 |

In the second replay Ana pays Eli $10 and Gus $40. Both routes settle
everyone. The second set of payments was also a [shortest plan](notes.md)
before Dev paid.

The [six-person lunch](notes.md)
shows a tradeoff. Keeping the busiest sender’s list as short as possible
at every step can require changing unpaid instructions after someone
makes a full listed payment.

## Limit

The second route requires departing from the original suggestions.
A partial payment is [uncommon](../../../design/payments.md#recording-transfers).
The comparison measures transfers. How burdensome they are depends on
how the friends send money.
