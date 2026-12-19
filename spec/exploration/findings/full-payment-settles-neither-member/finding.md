+++
kind = "coverage"
example = "tickets.full_payment_settles_neither_member"
control = "tickets.pay_dev_in_full"
+++

# Ana pays the full $10 suggestion and still owes $50

Ana pays exactly what her list says to send Cy. Both still have
open balances. The other suggestions remain intact until someone
makes a partial payment.

## Story

Ana and Bo owe $60 and $40 for tickets. Cy advanced $20, Dev $50 and Eli $30. Ana
sends the full suggested $10 to Cy.

## Expectation

An independent agent expected Ana to pay Dev $50 and Bo to pay Cy $10 and Eli $30.
The agent allowed other routes.

## Rule

[Settlement](../../../design/rules-of-engagement.md#balances-and-settlement-suggestions)
minimizes transfers across the group. One instruction can cover
only part of each balance.

## Comparison

In the [ticket replays](cases.py), Cy can still collect $10.
Paying Dev $50 first settles him. Either full payment preserves the
remaining list. The [accepted order case](../../../scenarios/settlement/test_payment_order.py)
covers a recipient who settles.

| Replay | Why a paid instruction returns |
| --- | --- |
| `seats.ten` | Bo pays Eli $10 of $20. A tie sends Ana to Cy for another $10. At $9.99 she still pays Dev. |
| `seats.three_times` | Two partial payments by Cy bring Ana’s $10 payment to Dev back twice. All three payments count. |
| `finale.forty` | After two installments, Bo must pay Dev $10 again to finish in four. One cent less from Cy leaves five payments. |

## Limit

The bill stays fixed and everyone pays toward current suggestions.
An [immediate repeat after one installment](notes.md) requires a
tie. A second installment can force the repeat.
