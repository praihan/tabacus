# The cent that breaks both matches

## 2026-12-17 · Research · Amount and member order

Of 24 assignments of IDs 1 through 4, twelve initially directed Ana
to send Cy $9.99. The other twelve gave Bo that instruction. For each
eligible assignment we recorded a single payment from Ana to Cy of
1¢ through $109.99 in cents, starting fresh each time (131,988 trials).

| First payment | Ana’s remaining recipients | Remaining group transfers |
| --- | --- | --- |
| $0.01 through $9.98 | Cy and Dev | 3 |
| $9.99 | Dev | 2 |
| $10 through $109.98 | Whichever of Cy and Dev has the lower ID | 3 |
| $109.99 | None | 2 |

At $10, Ana owes $99.99, Bo $109.99. Cy can collect $109.98, Dev
$100. Splitting Ana’s debt leaves both needing money from Bo, taking
four transfers. The lower recipient ID therefore gets all $99.99.
Cy came first in six assignments. In the other six the prediction held.

## 2026-12-17 · Research · An extra transfer on whole tickets

We assigned 4–13 tickets at $9.99 to two through four buyers and
separately to two through four cardholders, buyers first by ID.
We tried every positive assignment with more tickets than either
headcount. Of 204,402 ledgers, 49,089 suggestions of $9.99 left both
parties unsettled. Starting fresh for each, paying exactly preserved
the list and rounding up always added one transfer. The pair recurred
25,969 times. Another buyer gained two payments in 127 trials, as in
[`show.round_up`](cases.py).

### Why the extra transfer is necessary on this grid

Before payment every balance is a multiple of $9.99. After $10, only
the sender and recipient break that pattern. Any set of people who
can settle among themselves must include both or neither.

Connect people who pay each other in a new plan. Each connected set
of *k* people needs at least *k* − 1 transfers to link them. Restoring
the $10 leaves each set balanced because both people are in the same
set. Each set can settle its original balances in at most *k* − 1
transfers by clearing at least one balance at every step. So if the
refreshed list were shorter than the original list, the original plan
could have been shorter too.

There is also a way to finish with exactly that many transfers and
avoid paying the same person twice. Start with the unpaid list after
an exact $9.99 payment. Reduce one other payment by the sender and
one other payment to the recipient by a cent each. Have that second
buyer send the cent to the first payment’s destination. We checked
the counts and balances of this alternative in all 49,089 trials.
It can require a one-cent transfer.

## 2026-12-17 · Research · A penny discount removes the extra transfer

Ana, Bo and Cam split six $9.99 tickets equally. Dev and Eli each
cover three. IDs are 1–5 in order. We followed current suggestions
to settlement after Ana paid Dev either $9.99 or $10. At $59.94
this took four or five payments respectively. With a penny off Eli’s
card both routes took four. After $10, Cam’s $19.97 matches Dev.
Bo and Ana send Eli $19.98 and $9.98. An exact payment instead sends
Bo to Dev and Cam to Eli.

For each of 100 prices ending in 99¢ from $0.99 through $99.99,
try all 120 ID orders. Match first instructions for one ticket using
the same pair with and without a penny off Eli’s card. All 12,000
eligible pairs started with four transfers. Rounding up without a
discount left four more. With the discount, paying Dev left three
in all 6,000 comparisons and paying Eli left four in the other 6,000.
The wider check stopped at the refreshed lists.
