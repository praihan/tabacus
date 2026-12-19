# When an exact match competes with another shortest plan

## 2026-12-17 · Research · Skipping one exact match

Three payments would need three exact matches. Only $100 matches,
so the [boot replays](cases.py) need four. If Ana pays Dev first,
Fran must collect from Bo and Cy. Across all 36 relative ID orders
through the public API, 20 paid Fran directly. All four transfers
crossed purchases in the other 16, exactly when the earliest sender
and recipient came from different purchases.

Two isolated changes passed the 40 accepted stories and the direct
control but failed the first replay.

- Match each sender with the first exact remaining credit in ID order,
  solve the rest and sort. Ana pays Fran.
- Rank IDs by decimal strings, then restore numeric IDs and sort.
  Fran’s 11 precedes Dev’s 5. In the control Fran is 4.

## 2026-12-17 · Research · A penny changes six pairs

Hal covers Ana’s $70 boots and Ivy covers Bo’s $80 pack. Cy and Dee
share supplies in an 11:5 ratio. At $80, they owe $55 and $25. A cent
either way changes Cy’s share alone, since his weight is over half.
Eli’s card changes by the same cent. The other two cards stay at $40
and $10.

Five cards require at least five transfers. We enumerated every set
of five and six pairs among the 20 possible. A cycle can be shortened
by alternating additions and subtractions until a transfer disappears.
Every shortest plan is therefore a forest. Repeatedly pay each leaf’s
remaining balance and discard any nonpositive or incomplete solution.

| Supply total | Shortest plans | Keep both reimbursements | Keep one | Keep neither |
| --- | ---: | ---: | ---: | ---: |
| $79.99 | 4 | 4 | 0 | 0 |
| $80.00 | 8 | 4 | 3 | 1 |
| $80.01 | 4 | 4 | 0 | 0 |

Every plan counted takes six payments. We ranked these plans by the
written tie-break for all 24 sender orders and 120 recipient orders.
Interleaving senders with recipients has no effect. The two off-center
prices always gave the same pairs as each other. At $80, 980 orders
kept all six pairs, 704 kept two, 636 kept one and 560 kept none.
These are counts from comparing lists. The Casebook replays check
the model for the order where Ana, Bo, Cy and Dee have increasing IDs and
the three supply cards precede Hal and Ivy.

## 2026-12-17 · Research · The minimum group size

Skipping *k* matches unique on both sides needs at least 3*k* + 3
unsettled people. A tree on *h* people uses *h* − 1 payments, enough
to settle any balanced set by clearing one balance at a time. Two
matched people in the same tree must be alone in it, or paying each
other separately saves a transfer.

Consider all trees touching skipped pairs. Each needs at least three
people by uniqueness. If only the 2*k* matched people were present,
there would be fewer than *k* trees. Paying all pairs directly beats
that. The remaining people must therefore form a nonempty balanced
set. Settling them separately from the *k* pairs gives at least
*k* + 1 components. A shortest solution already needs that many
trees, each of size at least three.

We can always honor a skipped pair at the same count. Pay it directly
and settle the combined remainder of its two trees. This cannot cost
more, so it must tie, and that remainder forms a single tree. Repeat
for each skipped pair.

## 2026-12-17 · Research · The bound can be reached for any k

This construction uses whole dollars at the central price. Set
P = 2^k. Put k + 1 supply cards first in recipient order, with amounts
P, 2P, then descending powers from P/2 through 2. For k = 1 use only
the first two cards. Supplies total 4P − 2. Two people split them
in the ratio (2P + 1) to (2P − 3).

For i from 1 to k let Tᵢ be the sum of the first i + 1 supply cards.
Another k people each bought an item for Tᵢ on a separate friend’s
card. Put these buyers first in sender order by increasing Tᵢ. Put
their friends after the supply cards in the same increasing order.

For example, with k = 3, the cards for supplies hold $8, $16, $4 and
$2. Three buyers owe $24, $28 and $30. The two supply buyers owe $17
and $13. Here is the winning plan.

| Buyer | Cards paid |
| --- | --- |
| $24 | $8 and $16 supply cards |
| $28 | $4 supply card and $24 friend |
| $30 | $2 supply card and $28 friend |
| $17 and $13 | Both pay the $30 friend |

**Length.** Matching everyone directly where possible leaves just
supplies. The two supply debts are odd and all the cards even. No
proper nonempty subset balances, so supplies require k + 2 payments.
By the replacement argument the minimum overall is 2k + 2. Paying
as in the table, with each next buyer covering the next small card
and the preceding friend, achieves that length.

**Choice.** Consider the first buyer, and suppose their exact match
is skipped. Replace every other skipped pair with its direct payment
as above. The first buyer and their friend remain in different trees.
Any merge putting them together would have at least four people,
contradicting shortest length. The buyer’s tree now needs a net
credit of T₁ from the supply group. One supply buyer would make the
amount odd. Both would leave no positive net credit. Only the first
two cards sum to T₁, since powers of two give unique subset sums.

This three-person tree cannot have resulted from a merge. So even
in the original plan this buyer pays both cards in full. That beats
paying their own friend by recipient ID. Remove the three people and
repeat with the next buyer. In place of the consumed cards there is
now a single credit for their sum, held by the previous friend.
Subset sums are still unique because that credit represents a disjoint
block of the original powers of two. The next unused supply card
precedes the buyer’s friend. The same argument selects the next
two payments until only the last friend and the supply buyers remain.

**A penny either way.** Change the first supply card and the supply
total by a cent. The larger of the two supply shares takes the change.
A whole-dollar net credit must now contain both changed people or
neither. With both, its maximum is 2P − 3 dollars. Without either,
it is at most 3P − 2. Both bounds are below T₁ = 3P. If any match
were skipped, replacing the other skipped pairs would require a supply
subset with net credit Tᵢ. That is impossible, so every shortest plan
must now pay every matched friend directly. The supply group still
has no proper balanced subset, since including both changed people
cancels the two cent changes. The payment count stays at 2k + 2.

We checked the nine balance profiles for k = 1, 2, 3 and all three
prices using the public planner. One expense with weights proportional
to the debts reproduced each profile. The general result is arithmetic.
The hiking replays use actual separate purchases and different amounts.
