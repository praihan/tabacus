# Why every old instruction costs two payments

## 2026-12-20 · Research · A single transfer from the first list

After the $75 entry, the three debts match the three credits exactly.
Consider Ana sending Dev $5. This takes her debt from $85 to $80
and his credit from $65 to $60. All six balances are still open,
but the amounts no longer pair up.

We tried each remaining instruction as the first payment after the
rental through the public rules API. In each trial we followed the
new list to settlement. All five took five transfers totaling $245
after Gus paid.

| Old instruction followed | Debts left | Credits left |
| --- | --- | --- |
| Ana to Dev $5 | $80, $95, $65 | $60, $95, $85 |
| Ana to Eli $55 | $30, $95, $65 | $65, $40, $85 |
| Bo to Dev $60 | $85, $35, $65 | $5, $95, $85 |
| Bo to Flo $10 | $85, $85, $65 | $65, $95, $75 |
| Cy to Eli $40 | $85, $95, $25 | $65, $55, $85 |

The columns follow member ID order. Three more payments would need
one per sender and one per recipient. In every row the two lists
of amounts differ even after sorting. Four suffice because the
untouched pair can settle directly and the other four people need
at most three payments.

### Why one old instruction can add at most two

Start from a shortest plan for the current balances. Draw a line
between each sender and recipient in that plan. Each connected set
of people balances on its own. Connecting *n* people takes at least
*n* − 1 payments. Within such a set the rule can always settle
everyone in at most *n* − 1 payments by clearing at least one balance
per payment and two on the last one.

Suppose someone follows a single old instruction between a current
debtor and creditor for an amount that fits both balances. Only the
sets containing those two people need to change. Take their union.
It still balances. If those sets were separate, the combined group
of *n* people originally needed *n* − 2 payments. After the old
instruction, at most *n* − 1 more suffice. Including that instruction
costs at most two extra payments. If both people were in one set
already, the cost is at most one extra.

The bound assumes no further ledger changes except payments and a
return to the current list after that one instruction. The club
reaches the two-payment bound for all five lines.

### Keeping the same contacts

In `gear.contacts`, Flo can receive money only from Bo. That fixes
Bo’s payment to Flo at $85 and leaves $10 for Dev. Dev still needs
$55 from Ana, who has $30 left for Eli. Cy pays Eli $65. All five
amounts follow from the original contacts and the new balances.
