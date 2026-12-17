+++
kind = "coverage"
example = "receipt.itemized"
control = "receipt.combined"
+++

# Two $4.99 charges leave Maya owing Jo a cent

Check whether the Casebook catches carrying a rounding adjustment across expenses.

## Story

Maya and Jo each pay $4.99 toward shared purchases. They can enter a combined receipt
or two individual charges.

## Expectation

An independent agent expected the extra penny to alternate, leaving both square.

## Rule

Each charge rounds independently. The same member wins the tie on each item.
[Expenses](../../../tabacus-rules-of-engagement.md#expense)

## Comparison

Separate entries leave Maya owing Jo a cent. One $9.98 expense settles both.
[Replays](cases.py) · [Notes](notes.md)

## Limit

The amounts and equal weights cause two identical rounding ties.
