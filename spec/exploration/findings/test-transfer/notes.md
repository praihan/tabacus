# Why the test can remove a recipient

## 2026-12-20 · Research · Two new matches

After Bo sends Flo $1, the [shirt order](cases.py) has three debts
of $130, $99 and $160 and three credits of $98, $131 and $160.

Draw a line for each transfer. Four lines cannot connect six people,
so some set of at most three people must settle separately. All six
have a balance. No three can balance because the two smallest amounts
on either side add up to $229, more than the largest on the other
side. Only Cy and Flo match exactly. They must settle with each other
for the group to finish in four transfers.

After Bo sends Eli $1 too, the amounts on each side are $98, $130
and $160. Finishing in three payments forces all three pairs. Bo
can only pay Dev.

### What happens to the rest of a tested payment?

Consider sending part of one suggestion and recording it immediately,
with no other changes. Simply subtracting that amount from the line
still gives a plan of the same length. If the new list keeps that
sender and recipient together, **the entire list must be this plan**.

Suppose the new list kept the pair and did better. Add the amount
sent back to that pair. A shorter plan would now beat the opening
minimum. A better tie-break would also have won at the start.
Both lists have the same amount added to the same pair, so the
first difference still favors the same list.

The argument uses the fact that shortest plans have no cycles.
On a cycle, alternately adding and subtracting the same amount
until one payment disappears preserves every balance and shortens the plan.
Changing the size of an existing line preserves that property.
One can reconstruct the plan by repeatedly choosing a member with
only one remaining payment and settling that balance.

So if anyone else’s instruction changes after a single test, the
tester loses that recipient. In a public API check, $1.01 to Flo
kept all four other lines and left Bo paying Flo $98.99, just as
99¢ left him paying her $99.01. Exactly $1 removed the pair.

Finishing the original payment in full before anyone else acts
gives the same balances as a single transfer. This restores the
other instructions. It requires Bo to choose Flo himself at $1.
