+++
status = "open"
areas = ["payments", "settlement"]
+++

# Cy’s $10 goes to Dev before and after two installments but to Eli between them

Ana, Bo and Cy order $50, $20 and $10 of books. Dev and Eli each pay the
store $40. The first plan asks Cy to pay Dev $10. Two independent bank
installments are set up against that plan: Ana sends Eli $10 and Bo sends
Dev $10. Cy’s own $10 debt never changes.

| Confirmed installments when Cy checks | Cy’s suggested recipient |
| --- | --- |
| Neither | Dev |
| Only Bo’s | Dev |
| Only Ana’s | **Eli** |
| Both | Dev |

**Member expectation.** A fresh model expected Cy to go ahead and pay
Dev. It correctly predicted each bank confirmation changes only that
sender’s and recipient’s balances. The full-group payment plan also
depends on the balances of the other members. [Settlement rule](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

**Observed cost.** Suppose only Ana’s installment clears and Bo’s is
canceled. If Cy waits, three payments settle the remaining balances.
If Cy already paid Dev, his payment plus three remaining payments are
needed. Everybody can follow every subsequent refreshed suggestion and
still incur the extra transfer. Both comparisons also include Ana’s one
bank installment. Reversing the two confirmations keeps Cy paying Dev
throughout. Bank commitments and cancellation are story assumptions.
[Four Casebook replays](cases.py)

**Review question.** If a future preview identifies instructions that
appear unchanged, should it check the individual bank outcomes as well?
Across the five-member grid through $50, 480 of 8,290 third-party
instructions that matched at both endpoints could cost an extra transfer
when only one installment cleared. These are grid counts, not a rate for
real households. [Four-outcome comparison](../../experiments/bank_outcomes.py)

**With three banks, one early transfer can cost two.** Ana’s $50 team
kit is part of a $230 order. Her $20 payment to Fay appears before any
bank clears and after all three clear. If only Eli’s and Gia’s installments
clear, Ana can pay her entire $50 to Dev. Sending Fay $20 early instead
leaves Ana making two more payments. The group needs six transfers in
place of four, in addition to the same two installments. The fresh member
prediction expected Ana to check the list and to ask which version to use
if recipients changed. Seven replays cover the book and kit orders.
[Three-bank comparison and bound](../../experiments/bank-payment-bound.md)
