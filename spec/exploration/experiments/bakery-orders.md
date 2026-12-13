# When any two pastry buyers can pay Dev but all three cannot

Ana's $50 cake and three $10 pastry boxes come to $80. Dev and Eli each
advance $40. All three pastry buyers wrote down a $10 payment to Dev.
Ana sends Eli $30, leaving herself $20 to pay. Dev is then due $40 and
Eli only $10. The fastest finish has four payments, one per buyer.

Any two pastry buyers can pay Dev. The third can pay Eli and Ana can
reimburse Dev $20. If all three pay Dev, Ana must pay $10 to Dev and
$10 to Eli. That uses five payments. All the pastry buyers still clear
their own balances. A second fresh model expected the three written
payments and accurately described the two payments Ana would have to make.
[Casebook replays](../findings/027-pastry-payments/cases.py)

## Why the same issue extends to larger groups

Take `k` pastry buyers at $10 each. Ana orders a cake costing `(k + 2) × $10`.
Dev and Eli each advance `(k + 1) × $10`. Use member-order ties with Ana
first and Dev before Eli. Before Ana’s installment, the cake costs more
than either shop payer advanced. Ana must pay both people. Her smallest
possible payment to Dev is $10 because Eli can receive at most his advance.
In the suggested plan Ana pays that $10 to Dev and the remainder
to Eli. Every pastry buyer pays Dev. This gives Ana the earliest recipient
and the smallest possible amount on that first transfer.

Now Ana sends `k × $10` to Eli, leaving her with $20 to pay and Eli with
$10 to collect. Any proper subset of the pastry buyers may pay Dev. At
least one pastry buyer remains to pay Eli, so every debtor can still
finish with exactly one transfer. If all the pastry buyers pay Dev, Ana
must split her $20 and the group needs one extra transfer.

Checking all subsets of any fixed small size can therefore miss the one
extra payment in the whole group. Run
`python -m exploration.experiments.pastry_subsets 8` from `spec/` to
replay all 508 subsets for two through eight pastries.
[Subset check](pastry_subsets.py) · [General two-payment search](joint_bank_choice.py)
