# Research notes for `fewer-sends-more-receipts`

2026-12-13

## What the market search established

For each allocation we found the fewest transfers. Among plans that
short, we minimized the busiest diner’s sends and the busiest shopper’s
receipts separately. We then tested whether one plan could meet both
limits and whether allowing more transfers helped.

A cycle of payments can be shortened by alternately adding and
subtracting the same amount until one payment vanishes. Nobody gains
a transfer. In a cycle-free plan, someone with a balance has just one
payment. That payment clears the smaller of the remaining debt and
credit. Trying each such pair in turn, tracking the sends and receipts
each person has left, covers all feasible limits. For small cases we
also checked by enumerating tables of payments between diners and shoppers.

We counted each allocation once up to member order. Across 13,630,352
allocations, the limits conflicted on every shortest plan in 36,648
cases. Extra transfers met both targets in 353. The search used $10
steps. For diner/shopper counts 3/4, 3/5, 3/6, 4/4, 4/5, 4/6, 5/5 and
5/6, the respective maximum bills were $600, $460, $400, $420, $350,
$310, $300 and $280.

In the nine-person story every one of the 72 plans that kept everyone
to two transfers omitted Hal paying Ida. Trying each of the 38 possible
openings and then following the app always left a diner paying three
times. Twenty-four openings gave seven transfers and fourteen gave eight.
Two identical picnics in one group could settle in 14 payments but needed
16 with the cap. One extra payment is no general upper bound.

## When only the diners care

With three $30 boxes and advances of $10, $10, $10 and $60, a five-payment
plan leaves two diners paying Gia $30 each. The third makes all three
$10 payments. Six payments let each diner pay Gia $20 and a small shopper
$10. The extra deposit is necessary to give everyone two sends. Raising
one small advance to $20 and lowering Gia's to $50 removes that cost.

Through $250, 1,032 of 29,818 three-buyer, four-shopper allocations could
improve peak sends with extra payments and unlimited receipts.

## Why nine members

A shortest plan is a forest. Removing cycles never increases anyone's
workload. If the shortest plan is connected, any plan meeting both limits
can therefore meet them at the minimum length. With up to three diners
and a disconnected shortest plan, each component has at most two diners.
Every shopper already receives at most twice. If one receipt each is
possible, the minimum count equals the number of shoppers and every
shortest plan achieves it. The same reasoning applies in reverse.

That leaves four against four. In a disconnected shortest plan only a
two-send and two-receipt limit can conflict. A component with three
members on one side and two or three on the other can stay within two
when every balance fits within the two largest opposite balances.
To see this for a component that cannot be split, order the three debts
as a ≤ b ≤ c. With two claims u ≤ v, a < u and b < v, so pay those first
and split c between both remainders. With three claims u ≤ v ≤ w, swap
the sides if necessary so c > w. Lay out the two lists as adjoining
intervals of money. If a < u use a,b,c opposite u,w,v. Otherwise use
b,c,a opposite w,v,u. The two interior boundaries on each side alternate
with those on the other side, so no interval overlaps more than two others.

Suppose the limits conflict. In a plan meeting the send limit, a shopper
Y must receive from three diners. The remaining diner A settles separately.
By the component criterion, Y needs more than any two diners outside A
can pay. In a plan meeting the receipt limit, symmetrically, a diner X
owes more than any two shoppers outside a separate shopper B can collect.
Unless X is A or Y is B, each amount exceeds the other. Take Y to be B
by symmetry. B must be paid by A and at most one other diner. Subtracting
that other diner's amount shows A owes more than X. But A pays at most
two shoppers outside B in the first plan, and X owes more than they can
collect. This rules out four against four.

The earlier finite check through 31 units found all 212 four-against-four
conflicts in connected plans. The full interval construction and separate
scaling proof are in the experiment reports at Git revision `6d8dd20`.
