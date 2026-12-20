+++
kind = "surprise"
example = "clubs.five"
control = "clubs.six"
+++

# Five bank transfers settle two clubs with six suggested payments

The same teammates buy swimming caps and running vests. Following
both clubs’ lists takes six transfers. Making two extra ledger entries
lets them settle in five. Paying the combined balances first leaves
at least $40 to send again.

## Story

Each item costs $10. Ana, Bo and Cy order two, three and four caps
and four, two and three vests respectively. Dev, Eli and Flo cover
the purchases. Each club has its own Circle.

| Who pays | Swimming suggests | Running suggests | What they send in five transfers |
| --- | --- | --- | --- |
| Ana | Dev $20 | Eli $40 | Dev $50 and Eli $10 |
| Bo | Eli $30 | Flo $20 | Eli $50 |
| Cy | Flo $40 | Dev $30 | Flo $60 and Eli $10 |

## Rule

Each [Circle settles independently](../../../design/groups.md#membership).
Both [shortest lists](../../../design/settlement.md#plans) are
forced. Each buyer pays the person who advanced exactly their share.
No pair appears on both lists.

The friends can agree how much of each [transfer](../../../design/payments.md#recording)
counts toward each order. Ana applies $20 of her $50 to swimming
and $30 to running. She now owes Eli just $10 for running.

## Comparison

The [replays](cases.py) check each recipient and amount.

| How they settle | Bank transfers | Recorded payments | Money moved |
| --- | ---: | ---: | ---: |
| Follow both lists | 6 | 6 | $180 |
| Divide three transfers between clubs and pay Eli twice more | 5 | 8 | $180 |
| Pay the combined balances and then follow both remaining lists | 7 | 10 | $220 |

In `clubs.together` both orders belong to one Circle from the start.
Ana sends Flo $60, Bo sends Dev $50 and Cy sends Eli $70. Everyone
settles. In `clubs.three` the same transfers leave Flo owing $20 in
Running and due $20 in Swimming.

## Limit

[Five is the minimum](notes.md) for these two orders if both ledgers
must settle with actual transfers. The stories supply the bank receipts
and agreed allocations. The model checks each Circle separately and
cannot tell which entries share a receipt.
