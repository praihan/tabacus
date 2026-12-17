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

Run [bank_outcomes](../../experiments/bank_outcomes.py) with `5 5`.
Of 8,290 matching instructions, 1,570 disappeared after one bank cleared.
Only 480 actually cost an extra transfer. For three banks, `7 3 --banks 3`
gave no extra cost among 3,220 matches. At `7 8 --banks 3 --sample 1500`,
29 of 25,429 matches could cost two. The historical exhaustive seven-person
search through $60 found 1,295 of 7,821,513. Each instruction counts once
at its worst intermediate outcome. Bank confirmations are story assumptions.
