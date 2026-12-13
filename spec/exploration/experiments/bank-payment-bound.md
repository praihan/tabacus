# What can one early payment cost?

In the [team kit replay](../findings/025-two-bank-installments/cases.py),
Ana owes $50. Before any bank confirms, she sees $20 to Cy, $10 to Dev and
$20 to Fay. Three other friends arrange installments. The team’s final
plan still includes Ana paying Fay $20 if all three installments clear.

| What happens while Ana decides | Her remaining instructions if she waits |
| --- | --- |
| Eli pays Dev $20 and Gia pays Fay $20 | Pay Dev $50 |
| Bo then pays Cy $10 as well | Pay Cy $30 and Fay $20 |

If Bo cancels, waiting takes four outstanding transfers for the whole team.
Paying Fay early takes Ana’s $20 plus five outstanding transfers. The
difference is two. Both routes settle the same ledger, move the same amount
of cash and give each shop payer the correct reimbursement. The bank
outcomes are inputs to the comparison. The simulator calculated the
balances and settlement suggestions.

## A bound that applies after any number of confirmations

Consider any direct payment from someone who still owes at least its
amount to someone who is still owed at least its amount. Keeping this
one payment can add **at most two transfers** to the minimum for that
snapshot, even when the original suggestion has disappeared.

Draw the transfers in a shortest plan. Each connected set balances by
itself. A connected set of `n` people can always settle in at most
`n − 1` transfers by clearing at least one person on each payment. A
shortest plan therefore uses exactly `n − 1` in each such set.

- If the two parties are in the same set, it still balances after the
  payment. Its remainder can settle in at most the original number, for
  at most one extra transfer including the early one.
- If the parties are in different sets, their combined set still balances.
  Joining sets of size `n` and `m` gives a remainder needing at most
  `n + m − 1` transfers. The two original sets used `n + m − 2`.
  Including the early payment gives the two-extra bound.
- If the early payment clears either person, that person drops out of
  the remainder. Even when the sets are joined, the extra cost is then
  at most one. A proper installment on an original suggestion followed
  by an unaffected member’s full original suggestion also has a one-extra
  bound as shown in the [two-bank study](bank-timing-results.md).

The result assumes further changes have finished when the two plans are
compared. It does not predict a bank outcome. The isolated team member
expected Ana to check the live list before sending money and to confirm
which list the group was using if the recipients differed.

## Why the team needs seven people

Three distinct bank senders and a fourth person choosing whether to pay
already require four debtors. With only two creditors, a shortest original
plan for `d` debtors uses at most `d + 1` transfers. Every confirmed bank
payment here is a **proper** installment on an original instruction, so
every debtor still owes something. Every intermediate plan therefore needs
at least `d` transfers. The original list, with each installment deducted,
still settles everyone in at most `d + 1`, including Ana’s original
instruction. One extra is the most that instruction can cost in a group
with only two creditors. The four-debtor, three-creditor kit order gives
the smallest possible group for the two-extra result under these assumptions.

## Reproduce the comparison

Run `python -m exploration.experiments.three_banks 7 3` from `spec/`.
It covers all 18,914 labeled groups of seven with nonzero $10–$30 balances
and at least two members on each side. Three distinct senders schedule
proper installments on original suggestions in $10 increments. Among 5,005
sets of commitments, 3,220 other-sender instructions matched before and
after. None cost an extra transfer under any of the six intermediate
outcomes in that small grid. Larger balances yielded the team example.
A seeded sample can be reproduced with `7 8 --sample 1500`.
Twenty-nine of 25,429 endpoint-matching instructions in that sample could
cost two extra transfers. An exhaustive seven-member grid through $60
found 1,295 such instructions among 7,821,513 matching at both endpoints.
The simulator and independent balanced-component counts also agreed on all
109,771 distinct balance states visited by a separate check of two joint
payment grids, the seven-person $30 three-bank grid and the seeded $80
sample. [Completed grids](three-bank-results.md) · [Search](three_banks.py)

With only two banks, the complete seven-member $10–$30 grid produced
42,770 pairs of installments. Of 48,895 third-party instructions that
matched at both endpoints, 210 could cost one extra transfer at an
intermediate outcome. [Two-bank search](bank_outcomes.py)
