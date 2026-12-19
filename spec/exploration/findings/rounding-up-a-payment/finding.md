+++
kind = "surprise"
example = "tickets.round_up"
control = "tickets.exact"
+++

# Ana rounds $9.99 up to $10 and gets asked to send Cy another $99.99

The $10 counted in full. Ana’s next payment switches from Dev to Cy,
and Bo now has two people to pay.

## Story

Ana and Bo each buy a $109.99 concert ticket. Cy covers $119.98 and
Dev covers $100 at checkout. Tabacus suggests Ana pay Cy $9.99 and
Dev $100. Bo would pay Cy $109.99. Ana sends Cy $10 first and records
all of it against the tickets.

## Expectation

Before replay, an independent agent expected Ana to send Dev $99.99.
Bo could pay Cy $109.98 and Dev the last cent. The agent was unsure
whether the ledger would suggest a separate penny transfer.

## Rule

The [payment](../../../design/rules-of-engagement.md#payment) reduces
Ana’s debt and Cy’s credit by $10 each. Neither remaining debt matches
either credit, so two transfers cannot finish the job. Both the predicted
plan and the [suggested plan](../../../design/rules-of-engagement.md#balances-and-settlement-suggestions)
take three. Ana comes first by ID, and Cy’s ID is lower than Dev’s.

## Comparison

The [replays](cases.py) keep each buyer’s total at $109.99.

| Ana sends Cy first | Ana still pays | Bo pays | Group transfers |
| --- | --- | --- | ---: |
| $9.99 | Dev $100 | Cy $109.99 | 3 |
| $10 | Cy $99.99 | Cy $9.99 and Dev $100 | 4 |

In `show.round_up`, rounding adds one transfer overall but gives Cam
two more payments. His $29.97 to Eli becomes $9.99 each to Flo, Gil
and Hal. Bo makes one fewer payment.

## Limit

Ana intended the whole $10 to count. The second payment to Cy depends
on [member order](notes.md). An equally short plan can avoid it.
