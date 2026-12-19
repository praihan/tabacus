# Why the shortest return plan can have five new pairs

## 2026-12-17 · Research · Why the tie-break changes

Reversing any shorter plan would improve the original, so the minimum
is the same both ways. Five sellers require at least five transfers.
At that count each seller deals with one organizer.

When sellers owe money, Ana comes first. Flo cannot take Ana’s $30.
Gus can and comes before Hal. Bo pays the $10 Gus still needs. Cy
cannot send Flo $10 because Dev and Eli would each have $20 left
to cover balances of $10 and $30. Cy pays Hal. Dev pays Flo and Eli
pays Hal.

When organizers owe money, Flo comes first. She cannot cover Ana.
Bo and Cy come before Dev and Eli, so Flo pays them $10 each. Only
Hal can take Ana’s $30 as a whole payment and leave the remaining
amounts payable in two transfers. Gus pays Dev and Eli.

### Two isolated shortcuts

Negating balances, running the planner and reversing and sorting the
transfers passed all 40 accepted stories but failed both [replays](cases.py).
Doing this only when senders outnumber recipients passed all 40 and
`booth.advances` but failed `booth.fee`.

### Reversal with distinct amounts

We corrected one named bill to reverse balances while preserving a $2
payment and a tenth member’s zero balance. Each profile below uses all 2,880
assignments of debtor IDs 0, 7, 13, 103 and creditor IDs 2, 6, 8, 11, 90
within their roles.

| Debts ($) | Credits ($) | Shortest plans | Payments | Differ from simple reversal |
| --- | --- | ---: | ---: | ---: |
| 4, 5, 7, 8 | 2, 3, 4, 6, 9 | 5 | 6 | 492 |
| 3, 3, 4, 5 | 2, 2, 2, 3, 6 | 15 | 6 | 0 |
| 5, 5, 5, 5 | 4, 4, 4, 4, 4 | 3,000 | 8 | 0 |

In 126 assignments of the first profile no pair recurred.
We enumerated whole-dollar tables with those margins. A shortest
table has no cycle, since alternating increases and decreases
around one can remove a payment. Removing leaves then forces each
payment to be in whole dollars. Comparing sorted transfers in
each direction agreed with the public rules API in every trial.
These are counts of ID assignments on three fixed examples.
