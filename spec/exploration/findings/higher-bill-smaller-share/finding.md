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

[Proportional splits](../../../design/rules-of-engagement.md#expense)
give leftover cents to the largest fractional remainders. At $70.03,
Leo wins the only leftover cent with 3/7 of a cent against 2/7 each
for Maya and Jo. At $70.04, two cents remain. Maya and Jo each have
5/7 of a cent against Leo’s 4/7, so they get both pennies between them.

## Comparison

The [grocery replays](cases.py) keep both reimbursements. At $70.04
Jo sends 1¢ to Leo. At $70.05 Leo’s share stays $10.01 and Jo sends
that penny to Maya. Reusing the rounded shares as weights would
[miss Leo’s refund](notes.md).

| Other replays | What the correction changes |
| --- | --- |
| Five settled buyers (`delivery.up`) | Raising $110.05 by 1¢ reopens every balance. Three people owe 1¢ each. Mia collects 2¢ and Jo 1¢. |
| Eight open balances (`delivery.mias_card`) | The shortest plan grows from four payments to seven. Putting the penny on Flo’s card allows six. |
| Photo club (`album.forty`) | Raising $10.01 to $40 gives Mia her penny back. At $40.01 she keeps her original share. |

## Limit

The starting price and weights matter. [Exactly multiplying a price
by a whole number](notes.md) can never lower a share.
