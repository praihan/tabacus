# Dividing the transfers

## 2026-12-20 · Research · Both plans were possible at dinner

The plan construction rule takes the smaller of the remaining debt
and credit at each step. The seven transfers in `dinner.part` could
have been selected in this order from the original balances.

| Sender | Recipient | Amount | Settles |
| --- | --- | ---: | --- |
| Bo | Eli | $50 | Bo |
| Ana | Eli | $10 | Eli |
| Ana | Gus | $40 | Ana |
| Dev | Gus | $20 | Gus |
| Dev | Flo | $30 | Dev |
| Cy | Hal | $20 | Hal |
| Cy | Flo | $30 | Both |

Dev can make the fourth transfer first. The subsequent suggestions
then produce exactly the other six. In the public API we also placed
Hal’s $20 credit at each of the four positions in recipient ID order,
keeping the $50 debts and three $60 credits. All four opening lists
gave the lowest-ID sender every recipient.

The same reasoning applies to equally indebted senders if there are
as many creditors as senders, all but one of the credits exceed an
individual debt and the last credit is positive. Give each large
creditor one full debt from a distinct sender. The first sender can
cover all the differences and the small credit. This meets the lower
bound on payment count and uses the smallest possible payment to
each recipient from that sender. Member order decides who does it.

## 2026-12-20 · Research · Balancing the remaining work

Ana and Bo each owe $50 at lunch. Cy is due $70. Dev, Eli and Flo
need $10 each. In any shortest plan both senders must pay Cy and
someone must pay each of the other three. Five transfers suffice.

The smallest possible maximum is three payments per sender. Every
plan that achieves it gives one sender two of the $10 bills and the
other just one. Suppose the sender with one pays that bill first.
Keeping the rest of the list leaves three transfers for the other
person and one for this sender. They could now make two each by
taking one remaining $10 bill apiece and sending the rest to Cy.

This works whichever names occupy those roles. No choice among the
shortest plans can *always* minimize the busiest sender’s remaining
work and also preserve the rest of the list after any full suggestion.

The [lunch replays](cases.py) distinguish the arithmetic from the
actual suggestions. Tabacus starts with four transfers for Ana and
one for Bo. The friends instead agree Bo will pay Flo $10. That first
payment is **outside** the opening list. What happens next?

| Replay | Who pays Eli | Payments after Flo, Ana / Bo | Whole lunch, Ana / Bo |
| --- | --- | --- | --- |
| `lunch.ana_pays_eli` | Ana, as suggested | 3 / 1 | 3 / 2 |
| `lunch.bo_pays_eli` | Bo, by agreement | 2 / 2 | 2 / 3 |

Both routes move $100. In each, pay the $10 credits first and then
pay Cy to see that the five transfers satisfy the construction rule.
The change from three remaining transfers for Ana to two requires
moving Eli’s payment and changing how much each sends Cy.
