# Bounded comparisons from the December 13 investigation

Run the commands below from `spec/` with the project interpreter. Counts
describe the stated grids and payment choices. They are not estimates of
how often a household encounters a problem.

## Paying a suggestion in full

Run `python -m exploration.experiments.full_payment_grid grid 8 3`, changing
the size to 5, 6 or 7 for the other grids. Each member has a nonzero balance
of $10, $20 or $30 in either direction. Each labeled, balanced group with at
least two debtors and two creditors is tested. Apply each starting transfer
on its own and compare every unpaid sender, recipient and cent.
[Story 007](../coverage/007-full-payment/finding.md)

| Members | Groups | Full payments | Both parties still had a balance | Unpaid list changed |
| ---: | ---: | ---: | ---: | ---: |
| 5 | 600 | 1,820 | 40 | 0 |
| 6 | 3,450 | 11,940 | 840 | 0 |
| 7 | 18,914 | 77,560 | 2,380 | 0 |
| 8 | 107,338 | 493,416 | 27,720 | 0 |

The four grids checked 584,736 transfers. An additional seeded sample of
50 eight-person groups, with $10–$300 balances in $10 steps, gave 297 full
payments and zero changes. The five-person ticket case also kept the unpaid
list intact at each step in all 24 possible payment orders.

A shortest direct plan cannot contain a cycle. Shifting amounts alternately
up and down around a cycle until an edge vanishes would settle the same
balances in fewer payments. A cycle-free plan can be executed by settling
a member with just one incident edge and repeating. If a shorter remainder
existed after a full payment, adding that payment back would beat the original
count. If an equally short remainder won the tie-break, merging the same
transfer into the two sorted lists would preserve its lead. A duplicate
pair could be combined, or a cycle removed, to give an even shorter plan.
This argument assumes no other change to the ledger.

## Finishing an installment on the original schedule

Run `python -m exploration.experiments.scheduled_grid 7 4`. For each proper
$10 installment on each suggested transfer, only the installment payer
finishes their original list. Every other sender uses the new list. The
numerators count trials that leave a former creditor needing to forward
money. The denominators count all trials in that column.
[Story 008](../findings/008-scheduled-payment/finding.md)

| Members | Balance magnitudes in $10 steps | Groups | Old remainder still shortest | New plan one payment shorter |
| ---: | --- | ---: | ---: | ---: |
| 4 | $10–$80 | 2,064 | 1,176 / 11,760 | 1,344 / 1,344 |
| 5 | $10–$50 | 5,100 | 4,480 / 18,240 | 2,360 / 2,360 |
| 6 | $10–$50 | 47,800 | 58,160 / 208,800 | 27,180 / 27,180 |
| 7 | $10–$40 | 112,308 | 172,928 / 439,530 | 46,760 / 46,760 |
| 8 | $10–$300, seeded sample | 400 | 5,698 / 18,804 | 3,242 / 3,242 |

Recording the all-original, all-refreshed and mixed payments for every
four- and five-member trial independently confirmed the predicted amount
left to forward. In the seven-member grid, 12,740 still-shortest trials
left **more than one** former creditor with money to forward.

The original list, with the installment subtracted, is still feasible.
Adding the installment back to any new plan takes at most one extra
transfer, so the minimum remaining count can fall by at most one.
A shorter refreshed plan has to drop the original sender–recipient pair
entirely. If it kept even one cent on that pair, add the installment back
to the same transfer. The resulting plan would settle the starting balances
in fewer transfers than the original minimum. Consequently, when that one
sender finishes the old list and everyone else uses the new one, the old
recipient receives exactly the unpaid part of that transfer in excess of
their balance. With equally short plans, forwarding depends on the pairing.
The $100 ticket story falls into this latter group.

There is a stronger check for a member with a bank transfer already set up.
If the refreshed plan still includes the installment sender paying the
original recipient, every instruction equals the original plan with the
installment subtracted. To see why, add the installment back to that pair
in both lists. Each pair occurs only once, and its position is determined
by the IDs. Adding the same amount preserves both the transfer count and
the first difference in the tie-break. A winning alternative would
therefore already have won before the installment.

The simulator passed this check in 44,028 installment trials across four-
through seven-person grids and a seeded eight-person sample. The respective
grid limits were $80, $50, $30 and $20 per member in $10 steps. The sample
had 15 groups and a $120 limit. This comparison assumes a single recorded
installment on a current suggestion, with no intervening edits or payments.

## Correcting one cent on two creditors’ private meal

Run `python -m exploration.experiments.contribution_changes 7 3`. Two
creditors initially pay $18 each for their own $36 meal. Change their
contributions to $17.99 and $18.01, holding all shares fixed. Test both
directions for each eligible pair. A whole-payment change means at least
one sender's old and new sets of recipients have no member in common.
The final column counts corrections where **some** sender keeping the old
list, with everyone else using the new one, would overpay a creditor who
had no part in the meal. [Story 013](../findings/013-unrelated-receipt/finding.md)

| Members | Prior magnitudes | Corrections | At least one sender changes all recipients | Most such senders together | Uninvolved creditor can be overpaid |
| ---: | --- | ---: | ---: | ---: | ---: |
| 4 | $10, $20, $30 | 228 | 90 | 1 | 0 |
| 5 | $10, $20, $30 | 2,400 | 1,060 | 2 | 840 |
| 6 | $10, $20, $30 | 21,330 | 10,755 | 3 | 6,790 |
| 7 | $10, $20, $30 | 170,814 | 98,448 | 4 | 81,144 |
| 8 | $10, $20 | 70,448 | 41,510 | 4 | 24,808 |

## Returning payments after zeroing a duplicate charge

Run `python -m exploration.experiments.return_routes 3 3 24 --through`.
Enumerate positive $10-unit allocations on both sides of one expense.
Record every suggested payment, check settlement, then zero the charge and
contributions. The last column counts plans whose return legs differ from a
literal reversal of the recorded transfers. Every suggested return plan
used the same number of transfers as reversing the original.
[Story 015](../findings/015-return-routes/finding.md)

| Buyers | Merchant payers | Total charge range | Ordered allocation pairs | Different return plan |
| ---: | ---: | --- | ---: | ---: |
| 2 | 4 | $40–$180 | 43,452 | 0 |
| 3 | 3 | $30–$240 | 320,804 | 3,146 |
| 3 | 4 | $40–$140 | 57,057 | 658 |

For three buyers and three payers, the first difference on this grid
occurred at $80, in 6 of 441 ordered allocation pairs at that total.

## Grouping receipt lines

Run `python -m exploration.experiments.receipt_subtotals 2,1 12`. Each
ordered list of price residues represents all prices with those residues
modulo the sum of the weights. Adding that sum to a price adds exactly its
weight in cents to each member’s share in every layout. Among lists where
every member’s totals match for whole and fully itemized receipts, measure
how far the last listed member’s share can move with contiguous subtotals.
[Related receipt candidate](../coverage/005-receipt/finding.md)

| Weights in member-ID order | Lines | Lists | All shares agree at endpoints | Last member can differ | Largest difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2, 1 | 12 | 531,441 | 212,941 | 204,750 | 3¢ |
| 3, 2, 1 | 9 | 10,077,696 | 1,523,494 | 1,433,964 | 3¢ |
| 3, 1, 2 | 8 | 1,679,616 | 293,565 | 256,872 | 2¢ |

Enumerating every break placement independently checked the minimum and
maximum for all 243 five-line 2:1 lists, all 1,296 four-line 3:2:1 lists,
and 100 seeded nine-line 3:2:1 lists.

## Sharing the work of paying

Run `python -m exploration.experiments.lunch_effort 3 12`. Two buyers owe
the same amount, up to $120 each in $10 steps. Enumerate all ordered ways
the shoppers could have advanced their money, and all shortest ways to
reimburse them. Count the starting plans where a different shortest plan
would reduce the number of transfers the busiest buyer makes. The buyers
have the two lowest IDs in this grid. [Story 017](../findings/017-lunch-transfers/finding.md)

| Shoppers | Starting plans | Busiest buyer could make fewer transfers | Largest reduction for that buyer |
| ---: | ---: | ---: | ---: |
| 3 | 1,078 | 660 | 1 |
| 4 | 5,786 | 1,980 | 1 |
| 5 | 23,672 | 6,489 | 2 |
| 6 | 76,714 | 19,073 | 2 |

For seven shoppers the completed grid used a $60 cap per buyer. Of 553
starting plans, 89 could reduce the busiest buyer’s workload by one. A
larger seven-shopper run stopped at the time limit and is excluded.

Run `python -m exploration.experiments.workload_refresh 3 12 --orders`.
This compares a hypothetical tie-break that first minimizes the busiest
buyer's sends and then applies the existing member-ID ordering. After each
payment both rankings use only the balances that remain. The independent
enumeration also checks its ordinary ranking against the actual simulator
for every starting group.

| Shoppers | Largest debt per buyer | Starting groups | Initial full payments that change another instruction | Groups where at least one payment order exceeds the initial maximum sends |
| ---: | ---: | ---: | ---: | ---: |
| 3 | $120 | 1,078 | 660 / 4,114 | 660 |
| 4 | $80 | 1,036 | 449 / 4,616 | 280 |
| 5 | $70 | 1,211 | 957 / 6,191 | 124 |

Every starting group had at least one sequence that achieved its initial
workload target. Every sequence settled in the original minimum number of
transfers. In the lunch story, 18 of 24 legal sequences under the proposed
rule finish with two payments apiece. The other six finish with Ana making
three. These are counts of sequences, with no assumption about which sender
would act first. The current rule gives Ana three sends in all 24 orders.

### Does choosing a different first payment always work?

In the five-person lunch, either buyer can pay Eli $20 first and then both
can follow every suggestion, making two payments each. This held in all
120 ID orders. Paying Eli $10 first instead gives that buyer three sends
in all 120 orders. Paying him $30 first gives that buyer one. A larger example
shows why that workaround depends on timing. Two $80 buyers reimburse
seven shoppers who advanced $20, $60, $20, $10, $20, $10 and $20, in ID
order. The current plan assigns two sends to Ana and five to Bo. To settle
in seven sends, each shopper must receive their entire advance at once.
There are fourteen possible openings. Following the refreshed suggestions
after any one of them gives either two and five sends or five and two.

If Ana first follows the suggested $60 transfer, then chooses to pay the
first $10 shopper, following all remaining instructions gives three and
four sends. All alternatives settle in seven. Run
`python -m exploration.experiments.lunch_opening` to replay the fourteen
openings and the later choice against the actual rules.

### Counting incoming payments too

Run `python -m exploration.experiments.workload_receipts 18`. For three
buyers and three shoppers, enumerate every feasible payment table for
each pair of ordered allocations. Among the shortest tables, examine the
largest number of sends for any buyer and the largest number of receipts
for any shopper. Compare these with the simulator’s chosen plan.

For total bills from $30 to $180 in $10 steps, **all 70,584 groups** had
a shortest plan that achieved both workload minima simultaneously. In
6,588 groups the maximum sends per buyer could fall below the current
plan’s maximum while the maximum incoming payments per shopper stayed
the same or fell. This comparison measures each side’s maximum. The identity of
the busiest member can change between plans.
