+++
kind = "surprise"
example = "flat.follow"
control = "flat.adjust"
+++

# Sharing a $2 fee can keep two friends sending $1 back and forth

Jo sends the suggested $101. Maya owes her $1 for half the transfer
fee. Paying that dollar adds another fee and reverses the debt.
Sending $100 to begin with settles both friends in one transfer.

## Story

Maya pays $202 for a camera they share equally. Their transfer service
charges the sender $2 on top of every transfer. The friends agree to
split that cost too. They record the full transfer and a separate
expense paid by the sender.

## Expectation

Before replay I expected the fee to reopen the balance. Jo could
reasonably expect sending the full suggestion to finish her part.

## Rule

The [suggestion](../../../design/settlement.md#plans) settles the
current balance. A fee is a new [merchant charge](../../../design/expenses.md#recording).
Giving the sender credit for $2 and a share of $1 leaves $1 to collect.
Every full payment clears that dollar, then its fee creates the same
debt in reverse.

## Comparison

In [`flat.follow`](cases.py) three transfers totaling $103 and three
$2 charges leave Maya owing Jo $1 again. In `flat.adjust` Jo sends
$100 and pays the same $2 charge. Her remaining $1 debt cancels
Maya’s share of the fee.

A [1% fee](notes.md) can make a single transfer impossible. When
Maya gets the odd cent of a shared fee, $100.49 leaves Jo a penny
short and $100.50 leaves her a penny ahead. With Jo first by member
ID, $100.50 settles both.

## Limit

The services are hypothetical. Both friends apply each transfer in full
and share every charge, including fees on return payments. Paying a
$2 fee to return $1 would be unusual. If the sender absorbs the fee
privately, the original $101 settles the camera.
