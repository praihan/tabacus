# Two balances and two dinner portions

## 2026-12-17 · Research · Two IDs on one bill

Before dinner, Guest Jo owes $60 ($120 fare less $60 paid) and her
account can collect $100 ($60 pass plus $40 sent). At $30 per portion
they owe $90 and collect $70. The combined $20 debt matches a 1:2:1
split for Maya, Jo and Lee. A 1:1:1 split clears it.

No dinner share can erase Guest Jo's fare debt because Maya paid
the restaurant. We tried all 15 nonempty equal selections of the four
IDs. Keeping only the account for Jo left $60 between IDs. Keeping
only the guest left $100. Both retained all three real payments.
The [one-ID control](cases.py) assigns them to one ID from the outset.

## 2026-12-17 · Research · When both portions were intentional

Maya and Jo each order two portions. The food costs $10.01 and
the drinks $9.99. Both bills use the same named split on the same
day. Maya pays $5.01 and $4.99. Jo covers $5 of each bill, the
first under her guest ID and the second under her account ID.

Maya is ID 2. Jo's guest and account IDs are 1 and 3 in this
example. The [three versions of the order](cases.py) preserve the
contributions of each person and require no member payments.

| Weights | Maya’s food | Maya’s drinks | Result |
| --- | ---: | ---: | --- |
| Maya 2, Jo 1 on each ID | $5.01 | $4.99 | Settled |
| Maya 2, Jo 2 on ID 1 | $5 | $4.99 | Jo owes Maya 1¢ |
| Maya 2, Jo 2 on ID 3 | $5.01 | $5 | Maya owes Jo 1¢ |

With three spots, Maya’s fractional remainder is half a cent
on both bills. Jo’s spots each have a quarter on food and three
quarters on drinks. The [rounding rule](../../../design/rules-of-engagement.md#expense)
gives Maya one extra cent on food and Jo both on drinks.

With two spots each odd-cent bill gives one member strictly more
than half. With unequal proportions the larger proportion always
gets more than half. If the whole-cent part does not already put
it over half, its remainder exceeds a half cent and wins. At equal
proportions the lower ID always gets more. So one and the same
member pays more than half on both. No choice of fixed proportions
can preserve the two $10 totals with those bills and payments.

This argument assumes the same two participants and one agreement
for both bills. It does not cover separate one-off agreements.
