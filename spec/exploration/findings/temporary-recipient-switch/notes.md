# Research notes for `temporary-recipient-switch`

2026-12-13

## Why one early payment can cost two transfers

In the [kit order](cases.py), Ana owes $50. Her $20 instruction to Fay
appears when none or all of the three banks clear. If only Eli and Gia pay,
Ana could pay Dev $50 instead. Waiting takes four transfers across the group.
Paying Fay first takes that payment and five more. Both routes move the same
amount and settle everyone.

A connected group of n people in a shortest plan uses n − 1 transfers.
It takes that many to connect them, and settling at least one person per
payment suffices. Consider a payment that fits both remaining balances.

- Within a connected group, the group still balances. Settling it again
  after the payment costs at most one extra transfer including that payment.
- Across two groups, the combined group still balances. Connecting them
  costs at most one extra transfer, plus the payment itself. If either
  person settles, the remaining group is smaller and the bound drops to one.
- After a single proper installment, the old plan with that amount reduced
  still works. Its cost is at most one above the new minimum. See the
  [scheduled payment notes](../scheduled-payment/notes.md).

Three distinct installment senders plus Ana require four debtors. With
only two creditors, the original plan has at most one more transfer than
there are debtors. All debtors still owe something after proper installments.
Thus seven members are necessary to reach the two-extra example here.

## Intermediate outcomes

Different senders each scheduled part of a suggested payment. We looked
at instructions for other senders that matched in sender, recipient and
amount before and after all confirmations. What if someone followed
that instruction while only some of the payments had cleared?

For each possible subset of confirmations, we counted the payment plus
the fewest transfers needed afterward. We compared that with the shortest
plan at the same moment. Each instruction counted once per schedule,
using its largest extra cost.

We used nonzero balances and installments in $10 steps with at least two
creditors. Bank timing was an assumption.

- **Two banks, five members, balances through $50.** Of 8,290 matches,
  1,570 disappeared after one confirmation. Following the missing
  instruction actually cost an extra transfer in 480 cases.
- **Three banks, seven members.** Through $30, none of 3,220 matches cost
  extra. Through $60, the exhaustive search found 1,295 of 7,821,513
  matches that could cost two extra transfers. A separate sample of
  1,500 groups through $80 (seed `20261213`) found 29 of 25,429 matches
  with that cost.
