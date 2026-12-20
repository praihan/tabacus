+++
kind = "surprise"
example = "tickets.forward"
control = "tickets.wait"
+++

# Four $100 tickets lead to seven $100 transfers

Flo gets paid twice. She forwards the extra $100 to Gus, who passes
it to Hal, who sends it to Eli. Everyone checked just before sending.
If Flo waits for the buyers to record their transfers, she pays Eli
directly and the group saves two payments.

## Story

Four friends buy concert tickets for four others. Ana sends Flo $100.
Before Ana records it, Eli takes a penny off Bo’s ticket. Now Bo also
has a suggestion to pay Flo $100. He pays and records it.

Cy has paid Gus by the time Ana records her transfer. Dev pays Hal
before Cy records his. The friends rely on the ledger when they pay.

## Expectation

I expected Flo to have money to pass on. I wanted to see whether
following that new suggestion straight away could leave the next
person with the same problem.

## Rule

Only [recorded payments](../../../design/balances.md#calculation)
affect the [current list](../../../design/settlement.md#plans).
When Ana records her transfer, Gus still has $100 to collect on the
ledger. When Cy records his, Hal does too. Each delayed entry turns
a settled recipient into a sender.

## Comparison

All four buyers pay $100 apiece in [each replay](cases.py).

| When the group acts | Who forwards money | Transfers | Total |
| --- | --- | ---: | ---: |
| Each person forwards as soon as asked | Flo, Gus, Hal | 7 | $700 |
| Flo waits for the buyers’ entries | Flo | 5 | $500 |
| Ana records before the correction and everyone records promptly | Nobody | 4 | $400 |

At the fair in `fair.forward`, [every shortest plan](notes.md)
at the moment Flo checks sends her $100 to Eli. Ana has already
sent him $70. Waiting for Ana’s entry in `fair.wait` cuts the
total from $460.01 to $390.01. Both routes take six transfers.

In `festival.forward` Bo covers two tickets. He gets $400 and passes
on $200. Ana and Dev each get $200 and pass on $100. Only Gus receives
the exact amount due. The seven payments move $900 for $500 of tickets,
[the most possible with these delays](notes.md). In `festival.prompt`
Flo records her $200 before the correction and just $500 moves.

## Limit

The ticket example depends on member order and overlapping delays.
At most two transfers await entry at once. With three, a
[larger example](notes.md) moves $1,500 for seven $100 tickets.
In all these examples each sender waits for their own transfer to
appear before sending again.

In `matinee.pays_twice` Bo sends another $100 before his
first transfer goes on record. The group moves $500 for two $100
tickets. In `matinee.wait_for_bo` he stops at one and the group
moves $300. Repeating Bo’s mistake can [bring the same suggestion
back every six transfers](notes.md).

The stories supply the send times. The ledger establishes the
suggestions and recording order.
