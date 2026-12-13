# Can the two-transfer limit cost more than one extra payment?

Yes. Put two copies of the nine-person picnic into one Circle, with a
different set of diners and shoppers for each picnic. If the prices are
identical, the combined group can settle in **14 payments**. Keeping each
person to at most two transfers takes **16**. Amounts are allowed to move
between the two sets of friends in this comparison.

An independent search decomposes the group into balanced sets of buyers
and shoppers. In an unrestricted shortest plan, each such set can settle
on a tree. Under the two-transfer limit, the tree must be an alternating
path. The search tries each endpoint and follows the amount left to send
or receive after each step. Run these commands from `spec/`.

```text
python -m exploration.experiments.capped_paths 5,5,5,7 2,2,2,7,9
python -m exploration.experiments.capped_paths 5,5,5,5,5,5,7,7 2,2,2,2,2,2,7,7,9,9
```

For either side alone, its two-transfer target is achievable at the
14-payment minimum. Use two copies of the corresponding seven-payment
plan. The eighteen-member result is a mathematical comparison of feasible
payments. The [Casebook replays](../findings/019-market-receipts/cases.py)
cover the smaller member stories. [Path search](capped_paths.py)

Across 9,176 smaller allocations, the public planner, explicit payment
tables, tree search and independent path search agreed on their common
measures. The comparison covered 64 combinations of group size and total
bill, ranging from three buyers and four shoppers to five buyers and six
shoppers. [Payment tables](workload_tables.py) · [Tree search](workload_limits.py)

A further 76 checks used eight allocations near the completed search
boundary for each of the eight group sizes, plus their recorded examples.
After shuffling member order, the public planner matched the independent
minimum in every check. The tree and path searches also agreed on whether
two transfers per member were possible and how many they required.

## Why an extra transfer cannot help three diners

For any positive amounts and any number of shoppers, three diners can
face conflicting limits in a shortest plan, as in the first picnic.
If those limits conflict, **adding transfers cannot satisfy them both**.

If a shortest plan is connected, it already uses one fewer transfer than
there are people. Any plan meeting the two workload limits can have its
cycles removed while keeping those limits. The resulting forest uses at
most that many transfers, so it would already be a shortest plan.

If a shortest plan has multiple components, each contains a diner. No
component can have more than two of the three diners, so every shopper
receives at most two payments in every shortest plan. If the best incoming
limit is two, use a shortest plan that minimizes outgoing work. If the
best incoming limit is one, the minimum count equals the number of
shoppers, so every shortest plan gives each shopper one payment. In both
cases the individually best limits can already be met together.

The same argument applies with the roles reversed. Both sides need at
least four members for extra transfers to resolve a workload conflict.
Four against four also cannot show this effect, so the nine-person
market is the smallest possible. [Four-by-four argument](smallest-market.md)

## When only the diners care

Three $30 boxes can be settled in five payments when three shoppers each
advanced $10 and Gia advanced $60. Gia must receive at least two transfers,
and each smaller shopper must receive at least one. To finish in five,
two diners must each send their entire $30 to Gia. The remaining diner
must pay all three $10 shoppers. The identity of that diner can change.

The six-payment alternative splits Gia's $60 into three $20 transfers.
Each diner now has only one other payment. The smallest possible maximum
number of sends has fallen from three to two, at the price of one extra
deposit for Gia. Moving $10 of Gia’s merchant contribution to Fay gives
advances of $10, $10, $20 and $50. Five payments can then keep each diner
to two sends. [Two smaller-box replays](../findings/019-market-receipts/cases.py)

Across the 29,818 distinct three-diner, four-shopper allocations with
totals up to $250 in $10 increments, 1,032 allowed extra transfers to
reduce the maximum sends below its best value on every shortest plan.
For two diners and five shoppers through $300 the count was 2,753 of
32,061. These bounds treat all shoppers as willing to accept any number
of deposits. [One-sided workload search](one_side_workload.py)

## Why the cost can grow

As a mathematical boundary, scale successive picnics’ prices by factors
of 23, starting with one monetary unit for the first picnic. Each has
three small boxes costing five units and one family box costing seven.
The five shoppers advance two, two, two, seven and nine units.

In a single picnic, the only nonempty proper balanced division separates
the seven-unit family box and matching advance from the other seven
people. Their three five-unit debts and the two, two, two and nine units
of credit form the other block. In a Circle containing all the picnics, a
balanced component must balance **at every scale**. The sum of all smaller
picnics’ totals is less than one unit of the next larger picnic, so they
cannot cancel a nonzero difference at that scale.

Each seven-person block has one more shopper than diner. Each family-box
pair has equal numbers. A path can contain at most one seven-person block:
its alternating sides can differ in size by at most one. A seven-person
block cannot fit on one path alone, as the original picnic shows. Every
such block must therefore share a component with a family-box pair.
There are exactly as many pairs as blocks. Each block gets one pair, and
no separate pair component remains. For `r` picnics a capped forest has
`9r` members and `r` components, so it takes `8r` payments. These routes
exist by using the eight-payment plan within each picnic.

The unrestricted plan can keep the pairs separate, giving `2r` components
and `7r` payments. Thus the least extra count can grow by one per picnic.
The scaling is a proof construction. The identical-price two-picnic example
above gives the practical two-extra boundary without the price scaling.
