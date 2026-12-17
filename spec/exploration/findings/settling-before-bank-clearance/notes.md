# Research notes for `settling-before-bank-clearance`

2026-12-13

## When projected transfers depend on missing cash

If a scheduled transfer fits both current balances, neither party changes
sides. Exceeding either balance reverses at least one role. If all the
projected suggestions happen and the bank cancels, the entire promised
amount remains due between the original pair.

The historical four-member grid covered $10–$80 balances in $10 steps
and payments through $10 beyond the larger balance. None of 29,088
within-balance trials reversed a role. All 24,384 excess trials did.
In 6,816 cases multiple instructions depended on the missing money.

Two promises to one recipient can each fit separately. Together they
leave the excess to forward. In the five-person grid through $50, 49,770
of 119,610 pairs exceeded the recipient's claim and 2,590 required multiple
onward transfers. Both searches assumed at least two debtors and two
creditors. Keep the [confirmed and canceled paths](cases.py) as the
replay evidence. Revisit if the product supports pending payments.
