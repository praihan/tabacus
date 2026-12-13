+++
status = "open"
areas = ["expenses", "payments", "settlement"]
+++

# Dev received Cy’s $10. Why does the return go to Bo?

Six friends reimburse an $80 shop receipt twice after an old copy is
entered. The second time, Ana sends Eli $20 and Fay $20, Bo sends Fay $30,
and Cy sends Dev $10. They discover the duplicate and correct its charge
and merchant contributions to zero. Both rounds of bank payments happened.

**Member expectation.** A fresh model expected Ana, Bo and Cy to collect
$40, $30 and $10. It would reverse the four extra bank transfers and keep
the original purchase and all actual payments on record.

| Returning member | Reverse the extra transfers | Refreshed suggestions |
| --- | --- | --- |
| Dev | Cy $10 | Bo $10 |
| Eli | Ana $20 | Bo $20 |
| Fay | Ana $20 and Bo $30 | Ana $40 and Cy $10 |

**Design and result.** Both routes settle the group in **four payments**.
The current-balance tie-break compares plans in sender order. After the
correction the people who received the money are now the senders. Sixty of
the 720 member-ID orderings for these same amounts produced a different
return plan. Swapping Bo’s and Cy’s IDs alone preserved the original
outgoing transfers and made the return instructions their exact reverse.
[Settlement rules](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

**Practical consequence.** If Dev returns Cy’s actual $10 while Eli and
Fay follow the displayed list, Cy must forward $10 to Bo. If they refresh
after Dev records his return, the remaining instructions send each amount
back to its original sender. The four cases verify the original expense,
the corrected duplicate, the real payments and both alternatives. No merchant
refund occurred. [Replays](cases.py)

**Review question.** When members are unwinding duplicate reimbursements,
would explaining that they may return each original transfer help them
agree on one route? Here that costs the same number of transfers as the
suggestion. [Return-route experiment](../../experiments/return_routes.py)
