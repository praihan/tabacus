+++
status = "open"
areas = ["expenses", "payments", "settlement"]
+++

# Paying the bus ticket first can double the transfers needed to reimburse each card

Bo buys Ana’s $20 bus ticket. Cy pays Ana’s $30 admission, Dev pays Cy’s
$20 admission, and Ana buys Dev’s $20 meal. Each covers their own items.
Ana has $30 available today. The others can reuse money they receive.
They would like to match each purchase to a bank transfer to its cardholder.

| What the friends choose | Transfers | Extra cash needed |
| --- | ---: | ---: |
| Settle the group balances. Ana pays Bo $20 and Cy $10. | 2 | $0 |
| Match all receipts. Ana pays Cy $30, Cy pays Dev $20, Dev pays Ana $20, Ana pays Bo $20. | 4 | $0 |
| Pay Bo first, then match the remaining receipts in installments. | 8 | $0 |

**Member expectation.** The fresh model chose the four-payment sequence.
It expected Bo to finish $20 ahead, Cy $10 ahead and Dev even. All three
routes do that.

**Why the opening matters.** Ana’s $20 to Bo is on the app’s list and
exactly pays the bus receipt. After she sends it, the active three friends
have only $10 between them. Their full reimbursements are $30, $20 and
$20, so they need seven more transfers of at most $10 each. The replay
achieves seven. One of them would have to front another $20 to start
with a whole receipt. With a $20 admission for Ana, paying Bo first
leaves zero to circulate and the app correctly shows everyone settled.

**For review.** When explaining group settlement, distinguish paying each
cardholder in full from clearing each person’s net balance. The rules
optimize the latter. Available cash and matching transfers to receipts
are the friends’ stated preferences. Casebook verifies the charges,
actual transfers and net balances. [Settlement rule](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions) · [Four replays](cases.py) · [Cash requirement and exact transfer counts](../../experiments/receipt-cash.md)
