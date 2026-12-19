# Rounding at different levels of the same receipt

## 2026-12-17 · Research · Subtotals can change every recipient

| Print job | Paper | Ink | Trimming |
| --- | --- | --- | --- |
| Posters | Ivy $48.05 | | |
| Covers | Bo $8 | Gus $48.03 | |
| Flyers | | Cy $16 | Hal $48.04 |

The [four print replays](cases.py) keep every contribution. They
enter the total, each line, each row or each column as expenses.
The public rules API and Casebook agreed. No two fractional
remainders on any entry tie. With three open debts and three
distinct matching credits, each buyer has exactly one possible
recipient in a three-payment plan.

### Why five lines are necessary

To change every recipient across three plans with one transfer per
buyer, someone must move between the smallest and largest credit,
at least 2¢ apart. Merging two entries changes one person’s total by
at most 1¢ when proportions, IDs and contributions stay fixed.

Rounding error is allocated minus exact cost. The difference between
two members’ errors lies between −1¢ and 1¢ because the larger remainder
wins. A 2¢ increase on merging would force someone else down at least
1¢. Their error difference would have to move from −1¢ on each separate
line to +1¢ on the combined entry. This requires opposite tie-breaks
for the same two people. Reverse the argument for a 2¢ decrease.

When total and individual lines agree, the grouping must therefore be
at least two merges from each end. Five lines are the first possibility.

### What the accepted checks miss

In isolation we grouped exact weight maps, allocated cumulative costs
and subtracted the previous allocation. All 40 accepted stories passed.
Both itemized $4.99 variants failed. Applying the error only to unequal
weights let all four household stories and `printing.invoice` pass.
`printing.lines`, `printing.jobs` and `printing.services` still failed.

## 2026-12-13 · Research · A smaller subtotal example

At 2:1 Jo owes $4.99 on $14.98 or separate $4.99, $4.99 and $5
entries. Merging the first two raises her share to $5. Merging the
last two leaves it unchanged. In a 12-line search of contiguous
groupings, 212,941 price patterns agreed at both endpoints. The
largest difference was 3¢. Prices were taken modulo 3¢ since adding
3¢ changes shares by 2¢ and 1¢ in every grouping.
