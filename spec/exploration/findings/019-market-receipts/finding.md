+++
status = "open"
areas = ["settlement", "payments"]
+++

# If each diner sends twice, Gia must reconcile three payments

Ana, Bo and Cy order one $50 picnic box each. Dev, Eli and Fay pay $20
each at the stalls. Gia pays $90. Everyone wants the shoppers reimbursed.

| Six payments settle the picnic | Most payments by one diner | Most receipts for one shopper |
| --- | ---: | ---: |
| Follow the suggestions | Ana makes 3 | Dev and Gia receive 2 each |
| Each diner sends $20 to a different small shopper and $30 to Gia | 2 | Gia receives 3 |

**Member expectation.** A fresh model expected the agreed $50 per diner
and full reimbursement. Its own six-payment example gave one diner three
sends and Gia two receipts. It accepted other pairings and expressed no
preference about who handles more transfers.

**Why the trade-off is unavoidable.** Every diner who skips Gia would
have to send $50 to shoppers who can accept only $20 each. With at most
two sends, all three diners must therefore pay Gia. Six payments is the
minimum: no proper collection of $50 boxes costs exactly the sum of any
subset of the four advances, so any settling plan must connect all seven
members. [Settlement rules](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

**Boundary.** If Dev advances $30 and Gia $80, five transfers suffice
and nobody sends or receives more than twice. With the original advances,
reordering IDs never gave every diner two sends. In 1,260 of 5,040 orders,
both the busiest diner and the busiest shopper handled three transfers,
although a six-payment plan could reduce either workload.

**When one extra payment helps.** Add Hal’s $70 family box, advanced by
Ida. The seven-payment suggestion includes Hal reimbursing Ida directly.
No seven-payment plan keeps everybody to two sends or receipts. An
eight-payment route does. All 72 tables meeting the two-transfer limit
leave Hal paying Ida **nothing**, even though his box and her advance match.
Nine is the smallest group in which extra payments can meet both sides’
separately best limits on shortest plans. [Size bound](../../experiments/smallest-market.md)
A second fresh model independently suggested Hal pay Ida directly so she
would only have one deposit to match.
[Casebook replays](cases.py) · [Independent payment-table check](../../experiments/workload_tables.py)

**After the first transfer.** The diners agree on an eight-payment route.
Ana pays Fay $10. A fresh model expected her to finish with $40 to Ida.
The app instead suggests $20 to Dev and $20 to Eli. Among all 38
possible opening transfers on the 72 routes, following the refreshed
suggestions always left a diner making three payments. [Opening comparison](../../experiments/market_openings.py)

**Review question.** When considering whether to offer the two-sends-per-
diner route from [017](../017-lunch-transfers/finding.md), would it help
to show that Gia would need to match all three bank deposits? The minimum
transfer count alone gives the two routes the same rank. [Search across allocations](../../experiments/workload_limits.py)

With three **$30** boxes and $10, $10, $10 and $60 advanced, every
five-payment route makes one diner send three times. A fresh model’s
six-payment plan lets each diner send once to a $10 shopper and $20 to
Gia. Even a limit on sends alone can require an extra group payment.
[Boundary and comparison](../../experiments/picnic-scaling.md#when-only-the-diners-care)
