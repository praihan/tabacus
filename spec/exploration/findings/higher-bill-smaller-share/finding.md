+++
kind = "surprise"
example = "groceries.one_cent_more"
control = "groceries.two_cents_more"
+++

# Raising the grocery bill by one cent lowers Leo’s share

Maya corrects a settled receipt from $70.03 to $70.04. Leo’s share drops
from $10.01 to $10.00, so Tabacus suggests Jo send him a penny.

## Story

Maya bought groceries. Maya and Jo each took three shares and Leo took
one. Jo paid Maya $30.01 and Leo paid her $10.01. Everyone was settled
when Maya spotted the typo the next day.

## Expectation

Before replay, an independent agent expected Maya to absorb the extra
cent. It also considered the possibility that Jo would owe a penny and
Leo would get one back.

## Rule

[Proportional splits](../../../tabacus-rules-of-engagement.md#expense)
give leftover cents to the largest fractional remainders. At $70.03,
Leo wins the only leftover cent with 3/7 of a cent against 2/7 each
for Maya and Jo. At $70.04, two cents remain. Maya and Jo each have
5/7 of a cent against Leo’s 4/7, so they get both pennies between them.

## Comparison

The [two replays](cases.py) start with the same settled receipt and
payments. Correcting the total to $70.05 instead keeps Leo’s share at
$10.01. Jo still owes a penny, but it goes to Maya.

## Limit

The direction depends on the weights and the original total. Both
corrections leave the recorded payments intact.
