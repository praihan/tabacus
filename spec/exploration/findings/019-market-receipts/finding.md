+++
kind = "surprise"
example = "picnic.busiest_diner_sends_three"
control = "picnic.two_each_means_gia_receives_three"
+++

# If each diner sends twice, Gia must reconcile three payments

Evening out the diners’ work shifts an extra incoming transfer to Gia.

## Story

Ana, Bo and Cy each order a $50 picnic box. Dev, Eli and Fay advance $20 each and Gia
advances $90.

## Expectation

An independent agent proposed six payments and allowed one diner to send three.

## Rule

The minimum number of payments counts each transfer once regardless of who handles
it.
[Settlement](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

## Comparison

In the suggested six, Ana sends three and Gia receives two. With two sends per diner,
Gia reconciles three receipts instead. [Replays](cases.py) · [Notes](notes.md)

## Limit

Counting sends and receipts measures workload only if each takes comparable effort.
