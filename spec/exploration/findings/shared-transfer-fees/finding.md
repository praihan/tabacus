+++
kind = "surprise"
example = "fees.dollar"
control = "fees.one_less"
+++

# A 99¢ fee lets Maya settle with a penny. A $1 fee keeps the debt going.

Maya owes Jo 50¢. She sends 1¢ and covers Jo’s share of the next
fee. At 99¢, Jo’s share clears the remaining 49¢. At $1, Jo now
owes Maya a penny.

## Story

Maya pays $100 for Jo’s supplies. Jo sends her $100. Their payment
service charges the sender a flat fee on top of every transfer.
They record each fee as a separate expense shared equally. Maya has
the lower ID and owes Jo 50¢ after the first fee in both stories.

## Expectation

An independent agent expected repeated 50¢ payments at a $1 fee if
both followed the suggestions. It suggested settling another way.
We then tested whether sending less through that service could work.

## Rule

The [payment](../../../design/rules-of-engagement.md#payment)
reduces Maya’s debt. As the sender, she also covers Jo’s part of
the new [fee expense](../../../design/rules-of-engagement.md#expense).
On a 99¢ fee Maya takes the extra cent, leaving Jo’s part at 49¢.

## Comparison

With a $1 fee, the same penny can go back and forth forever. Any
payment up to the amount owed [keeps a debt outstanding](notes.md).
The [replays](cases.py) show two ways to settle.

- **`fees.overpay`** — Maya sends 51¢ and Jo returns 1¢. They pay
  three fees including the original one.
- **`fees.allow_for_fee`** — Jo starts by sending $99.50. They pay
  one fee.

When three members pay toward current suggestions, a $1.19 fee costs
at least $5.95 in total. A $1.20 fee prevents settlement. A $1.21 fee
can cost just $3.63. With four members, $1.20 works but five more
transfers move $1.60 and cost $6 in fees.

## Limit

The service charges even on a penny. Members record each fee separately,
split it equally and add no other bills.
