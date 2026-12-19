+++
kind = "surprise"
example = "power.redivide"
control = "power.swap"
+++

# Leo and Bo change their shares. Maya now owes Jo a penny.

Maya still covers 35% of both power bills and Jo still covers 15%.
Neither bill changed. A different person gets the rounding adjustment
on each bill, leaving Maya and Jo with a payment between them.

## Story

Bo paid $40.01 and $40.03 for their shared studio. Maya, Jo and Leo
reimbursed him and everyone settled. Leo and Bo then corrected their
half of the agreement from 10% and 40% to 20% and 30%.

## Expectation

After a search identified the bills, an independent agent saw just the
household story. Before the settlement replay it expected only Leo to pay
Bo, probably $8.01, with some uncertainty over the last cent.

## Rule

Correcting the [dated agreement](../../../design/rules-of-engagement.md#dates-and-corrections)
recalculates each bill. [Rounding](../../../design/rules-of-engagement.md#expense)
compares everyone’s fractional cents, including those of people whose
percentages stayed the same.

| Bill | Who got the leftover cents before | Who gets them after |
| --- | --- | --- |
| $40.01 | Bo | Maya |
| $40.03 | Jo | Bo and Leo |

## Comparison

The [replays](cases.py) keep all three reimbursements. Leo owes Bo
$8.01 as predicted, and Maya owes Jo a cent. If Leo and Bo simply swap
their original percentages instead, only Leo pays Bo, this time $24.02.

In `hosting.all`, Maya’s rate stays at 19.65%. A penny increase on
one invoice cancels a penny decrease on another. Keeping the fourth
invoice on its own split leaves Maya owing Jo 1¢.

## Limit

With two people redistributing their share, changing both Maya’s
and Jo’s costs requires at least two bills. For seven settled members
[six invoices can change](notes.md) while only one penny is due.
