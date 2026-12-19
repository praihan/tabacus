# When the rate falls and an old share rises

## 2026-12-17 · Research · One page

Each row has two cents left to allocate. The two largest fractional
remainders receive them.

| Pages | Ada | Bea | Cal | Eli |
| ---: | ---: | ---: | ---: | ---: |
| 147 | 88/147 | 115/147 | 91/147 | — |
| 149 | 62/149 | 61/149 | 51/149 | 124/149 |
| 150 | 49/150 | 37/150 | 67/150 | 147/150 |

## 2026-12-17 · Research · How many old shares can go up?

Keep a positive price and every old weight fixed. Add one participant
with a positive weight. At most half the original participants can pay
more on that expense, each by at most a cent.

Every old exact amount falls. An increase therefore requires the same
whole-cent part, missing a leftover cent before and getting one now.
Each such person’s fractional remainder must have fallen.

Suppose *k* of the *n* old participants pay more. Before, their average
remainder is at most (*n* − *k*) / *n*. To see this, let *a* people win
a cent. The remainders sum to *a*. Each of those *a* winners ranks at
least as high as every one of the *k* people. So the average for the
*k* people is at most *a* / (*a* + *k*), and *a* is at most *n* − *k*.

After, their average is at least *k* / (*n* + 1). Apply the same argument
to one minus each remainder, exchanging winners and losers. These
complements sum to the number of people who missed a cent. If more
than half the original participants paid more, the old upper bound
would be below one half and the new lower bound at least one half.
That contradicts the fall in every one of their remainders.

With 1, 1, 58 and 60 pages on $2.99, both single pages rose from 2¢
to 3¢ in the public API. Adding the payer’s page changed the other
two shares from $1.45 and $1.50 to $1.43 and $1.48. The payer owed
2¢. Here the three single pages tie, so ID order matters.

## 2026-12-17 · Research · Several bills

The second print job has 2, 3, 5 and 190 pages. Adding Eli’s page after
the $14.19 reimbursement changes three shares on each fee without ties.

| Fee | Whose cost rises 1¢ | Dee’s share | Eli’s new share |
| --- | --- | --- | --- |
| Sheets $4.49 | Ada | $4.27 to $4.24 | 2¢ |
| Ink $4.65 | Cal | $4.42 to $4.39 | 2¢ |
| Binding $5.05 | Bea | $4.80 to $4.77 | 2¢ |

In a prediction about two shared delivery fees, an independent
agent expected the treasurer to refund all four members and nobody
else to send money. It flagged rounding as a source of uncertainty.
The [two-fee change](cases.py) leaves the third fee on a one-off split.
Two people owe a penny each after the correction. The three-fee
version shows why the limit of half the participants on a **single**
bill does not apply to their totals.

### Why all three increases need at least three fees

Measure rounding error in cents as allocated minus exact. Errors
sum to zero and no two differ by more than one. For any three of
the four old participants the sum of their errors is therefore at
least −3/4. With a fifth participant the sum for those same three
is at most 6/5. To see the latter, add the six differences between
one of the three errors and one of the two outside errors. The
result is five times the sum for the three and cannot exceed six.

Their exact total falls on each fee. Their rounded total can rise
by less than 3/4 + 6/5 cents, hence at most one cent per fee. If
each of the three pays more overall, that requires at least three
cents of increase.

### Larger groups

At most *n* − 1 of *n* original shares can rise across bills because
total prices stay fixed. We used weights 2 through *n* and a last
weight bringing the sum to 1,000. The payer added one unit. For each
small participant, take the first price from $10.01 to $19.99 in cents
with no remainder ties before or after that raises just their share
by 1¢ and leaves the other small shares unchanged.

For *n* = 2 through 14 we found all *n* − 1 prices. The public API
confirmed that after paying the original bills and correcting the named
agreement, each smaller participant owed the largest 1¢. At 15, only
13 of 14 prices existed within these bounds.
