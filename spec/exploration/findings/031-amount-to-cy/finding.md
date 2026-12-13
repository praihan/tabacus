+++
status = "open"
areas = ["payments", "settlement"]
+++

# Ana can pay Cy $10 or $30 in a shortest plan. Sending $20 costs a transfer.

Ana and Bo each order a $40 produce box. Cy advances $30 and Dev $50.
Ana writes down $30 to Cy and $10 to Dev. Bo sends Dev $20 of his $40.
Now Ana and Bo owe $40 and $20, and both shoppers are due $30. The live
list still includes Cy as Ana’s recipient, but her amount is now $10.

| Ana sends Cy | How the remaining payments settle the group | Transfers including Ana’s first payment |
| ---: | --- | ---: |
| $10 | Ana sends Dev $30, Bo sends Cy $20 | 3 |
| $20 | Ana sends $10 more to Cy and $10 to Dev, Bo sends Dev $20 | 4 |
| $30 | Ana sends Dev $10, Bo sends Dev $20 | 3 |

**Member expectation.** A fresh model would follow the refreshed list.
If the $30 were a promise to Cy, it would keep the original list and
have Bo finish paying Dev. Both routes settle in three transfers after
Bo’s confirmed installment.

**Observed boundary.** The simulator tried all 3,000 positive cent
amounts Ana could send Cy without overpaying. Exactly $10 and $30
preserved the shortest count. Each of the 2,998 others took four transfers.
Sending the $20 midpoint is still a valid reimbursement and everyone
collects the right amount. [Three Casebook replays](cases.py) ·
[Cent-by-cent comparison](../../experiments/recipient_amounts.py)

In the four-person grid with balances up to $80, 1,680 of 8,256
debtor-recipient pairs had a full $10 step between two workable amounts
that would increase the transfer count. These are counts of tested pairs.

**For review.** If an interface offers alternative amounts for one
recipient, two workable choices need not make the amounts between them
equally short. The existing tie-break selects the current $10 instruction.
[Settlement rule](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions) ·
[Decision D001](../../decisions/D001-partial-payment-ties.md)
