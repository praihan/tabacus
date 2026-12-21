+++
kind = "surprise"
example = "households.breakfast"
control = "households.listed"
+++

# Two households settle the $60 difference and still send $120 each way

Ana pays Eli $60 from one household account to the other. The
accounts are now even. Every three-payment plan to settle the six
individuals moves another $240 between those same two accounts.

## Story

Six friends divide five purchases equally, $120 per person. Each
household shares one account and pools all costs. The Circle credits
the member who used the card for each purchase.

| Household | Purchases | Total paid | Share |
| --- | --- | ---: | ---: |
| Ana, Bo and Cy | Bo $60 for parking, Cy $240 for admission | $300 | $360 |
| Dev, Eli and Flo | Eli $60 for breakfast and $180 for lunch, Flo $180 for dinner | $420 | $360 |

## Expectation

Before replay I expected the households to consider themselves
settled once the first account paid the second $60. I wanted to
know whether choosing the sender and recipient could settle the
members too.

## Rule

[Balances](../../../design/balances.md#calculation) belong to
individuals. After Ana pays Eli, Ana and Bo owe $60 each. Cy can
collect $120. Dev owes $120 and Eli and Flo can each collect $60.

To [finish in three payments](../../../design/settlement.md#plans),
each person can send or receive only once. Dev has to pay Cy $120.
Ana and Bo must pay Eli and Flo $60 each. Every payment crosses
households regardless of the tie-break.

## Comparison

In the [replays](cases.py), the same accounts move the first $60.

- **Ana pays Eli for breakfast.** The friends follow all three new
  instructions, including Ana sending Eli another $60. The accounts
  move $300 in total.
- **Bo pays Flo as suggested.** Only Ana to Cy and Dev to Eli remain.
  Both would be within one account. Nobody sends more money and four
  individual balances stay open.

In `households.even`, Ana buys breakfast herself. Each account pays
$360 from the outset. All three payments still cross households.

## Limit

Pooling is an agreement outside Tabacus. Even if the friends record
the $60 as [separate payments](../../../design/payments.md#recording), Cy
already has $120 to collect and sending money can only increase
that credit. Dev already owes $120 and receiving money can only
increase that debt. With separate personal funds the individual
obligations could matter to the friends.
