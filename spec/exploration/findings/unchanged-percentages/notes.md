# How two unchanged percentages lead to one payment

## 2026-12-17 · Research · Two bills without ties

For $40.01, Bo’s remainder falls from 0.40 of a cent to 0.30. Maya’s
0.35 becomes the largest. For $40.03, Jo’s 0.45 originally beats
0.05, 0.30 and 0.20. Afterward Leo’s 0.60 and Bo’s 0.90 take the
two remaining cents. Maya’s and Jo’s exact proportions never changed.

Among pairs of distinct bills from $40.01 to $40.19, 152 of 48,814
eligible combinations shifted two unchanged members’ totals by 1¢
in opposite directions. We used positive rates in 5-point steps.
The first fixed rate was at most 70%, the second smaller. The other
two shared at least 20%. We tried every increase of the third rate
at the fourth’s expense and excluded all remainder ties. The search
compared one-off shares. The named replay checks actual suggestions.

### Only one unchanged member per bill can be affected

The unchanged members retain their remainder order. If the changing
pair’s remainders still have the same sum, one can rise only as the
other falls. At most one award changes hands with outsiders. If their
sum increases by a cent, both must rise. They can gain zero to two
awards while one more cent is available. The outsiders’ count changes
by at most one. Reverse the argument for a decrease.

We tried 156,849 positive integer percentage splits among four members
at every cent from $40 to $40.99. All 15,684,900 corrected definitions
matched tripled one-off weights in reverse order. Grouping by price,
fixed pair and fixed rates gave 2,258,625,600 unordered comparisons.
One fixed share changed by 1¢ in 379,319,376. Neither changed otherwise.

## 2026-12-17 · Research · Six changed invoices and a single penny due

Maya pays six hosting invoices totaling $43.70. Seven projects split
them by file count. The other six people reimburse Maya $35.11 between
them. They then correct the owners of six of the 10,000 files. In the
order Jo, Leo, Bo, Maya, Eli, Flo, Gus the counts change by −3, −2,
−1, 0, +1, +2 and +3.

| Invoice | Whose share falls by 1¢ | Whose rises by 1¢ |
| --- | --- | --- |
| $6.22 | Jo | Leo |
| $5.13 | Leo | Bo |
| $6.39 | Bo | Maya |
| $11.37 | Maya | Eli |
| $6.87 | Eli | Flo |
| $7.72 | Flo | Gus |

No remainders tie. Every middle person has one increase and one
decrease. Only Gus owes Jo 1¢. Keeping $11.37 on its original
weights as a one-off removes the fourth row. Maya owes Jo 1¢ and
Gus owes Eli 1¢. We tried all 64 ways to put the invoices on the
named agreement or one-off terms. Each row changed exactly when
on the named agreement. The counts for zero, one, two and three
suggestions were 1, 21, 35 and 7 respectively.

### Why six invoices is the limit

Hold bills, payers and transfers fixed and change one agreement.
Rank members from largest proportion decrease to largest increase,
starting at zero with ties sharing a rank. Each reassigned cent moves
strictly up the ranks.

Indeed, if one posted amount falls and another rises, their difference
falls by at least 2¢. Largest remainders keep the error in this
difference within 1¢. The two extremes would require the same people
to win opposite ties. The unrounded difference therefore falls too,
so the second member’s proportion rose more than the first’s.

Weight each posted cent by rank. Each reassignment raises the sum
by at least one. Unchanged balances rule out any reassignments.
If one penny settles seven people, the change in the sum is at most
six. The table achieves six changes on six bills.

As a check including ties and changed participation, we used the
public API to allocate 1¢ through 11¢ among four people. We tried
all nonnegative integer weights totaling 1 through 10 with no common
factor, omitting zero weights. For each charge we compared all
unordered pairs of the 831 agreements. In 3,616,389 of the 3,793,515
comparisons some amount changed. Every person whose cost increased
ranked above every person whose cost fell in each such comparison.
