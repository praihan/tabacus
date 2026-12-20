# Which first payments leave usable suggestions?

## 2026-12-17 · Research · One payment under a $1 minimum

We held the kit order and IDs fixed. For each pair we tried every first
payment from $1 up to the smaller open balance, in cents. The table
tests only the next suggestions. Other plans may still work.

| First transfer | Amounts tested | Every remaining suggestion at least $1 |
| --- | --- | --- |
| Ana to Cy | $1 to $39.99 | None |
| Ana to Dev | $1 to $40 | $1.01 to $39 |
| Bo to Cy | $1 to $39.99 | $1 to $38.99 |
| Bo to Dev | $1 to $40 | $1.01 to $39 |

All 15,602 first transfers were tried. In 11,400 the refreshed list
worked under the minimum. In 400 a member’s nonzero balance fell below
$1. In the other 3,802 all nonzero balances were at least $1 but the
list still contained a smaller transfer.

Neither debt matches a credit. All three-transfer direct plans need
a penny. The four payments in `kits.half` are therefore minimal.
`kits.forward` trades a payment for $39.99 in forwarding.

## 2026-12-17 · Research · An exact match can block another buyer

If Cal pays Ivy $4.50, Ada and Bea owe $1.50 and $2.50 to Gus and Hal,
each due $2. Ada cannot split $1.50 or leave either recipient short 50¢.
If Cal waits, Ada must pay Ivy. Bea cannot send anyone $2 or send Ivy
$2.50 without leaving a 50¢ balance. The only partial payment to Gus
or Hal that leaves at least $1 on both sides is $1. So Bea must send
Ivy $1.50 and one of the others $1. Cal pays all three. Six payments
suffice and fewer cannot work.

## 2026-12-17 · Research · Comparing every plan on a 50¢ grid

We enumerated ordered lists of equal total debt and credit with each
amount at least $1 in 50¢ steps. Totals ran through $10.50 for two or
three people per side, $10 for three against four in either direction,
and $8.50 for four against four. Buyers had odd IDs and cardholders
even IDs, increasing within each list.

For each list we recorded one bill with contributions equal to credits
and weights proportional to debts. Across 507,624,208 tables of 50¢
transfers with the required totals, none beat the suggested plan on
payment count or tie-break. Here are the shortest plans excluding 50¢
payments for the 519,684 lists on that grid.

| Outcome on this grid | Lists |
| --- | ---: |
| The suggested plan already works | 341,955 |
| Another plan of the same length works | 147,985 |
| One more transfer is necessary | 15,928 |
| Two more transfers are necessary | 258 |
| No direct plan works | 13,558 |

## 2026-12-17 · Research · Why changing member order cannot remove the penny

Ana and Bo each owe $50.01. Cy and Dev can each collect $25 and
Eli can collect $50.02. Eli needs money from both buyers, so four
payments are necessary. In any four-payment plan Cy and Dev must
each get one payment.

The first buyer by ID can pay both $25 cards and send Eli the last
penny. That puts every recipient on this buyer’s list in ID order
and gives Eli the smallest possible positive amount. Any other choice
either skips an earlier recipient, sends more to Eli at the first
difference or moves on to the next buyer sooner. All three lose
the tie-break regardless of recipient order.

For all 120 assignments of IDs 0 through 4 the public rules API gave
the first buyer both $25 cards and the penny. If that buyer pays Cy,
a penny remains in the three transfers left. If the other pays Cy,
the first pays Dev and both pay Eli $25.01. See `band.ana` and `band.bo`.

## 2026-12-17 · Research · How many payments can require a different choice?

A choice differs when the exact sender, recipient and amount are
absent from the current suggestions. Record immediately. Suppose
*m* buyers and *n* cards have a usable direct plan with the original
minimum of *p* transfers. At most *p* − max(*m*, *n*) different
choices suffice. Reserve one payment for each member of the larger
side, breaking a tie either way. Make the other payments first. The
reserved payments prove one per member of that side suffices. Each
has at least $1 left, so any shortest refreshed plan works.

For a six-person example in ID order, three buyers owe $1, $1 and
$4.50. Three cards are due $1.50, $2.50 and $2.50. Five payments
are necessary because no smaller subset balances. Each $1 buyer
has to pay a different $2.50 card or leave someone needing just
50¢. The last buyer then pays $1.50 to each card. We recorded all
120 orders of both assignments through the public rules API. Of
those 240 routes, 180 took two different choices and 60 took three.

### No fixed number suffices for all group sizes

Take *t* people in each of four roles in ascending ID order. The
first buyers each owe $10.01, the second buyers $15. The first
cardholders each need $10, the second $15.01.

Any connected set of people paying only one another must balance.
No two or three do. A plan needs at least 3*t* transfers, since
connecting any *k* people requires at least *k* − 1 transfers. At
that minimum everyone belongs to a separate set of four. The only
balanced fours have one person of each kind. Within any such four
there are just two three-payment plans.

| Buyer | Earlier in the tie-break | Usable at $1 minimum |
| --- | --- | --- |
| $10.01 | $10 to the first card, 1¢ to the second | $10.01 to the second |
| $15 | $15 to the second | $10 to the first, $5 to the second |

It takes at least *t* different choices, even if the computer can
regroup people between payments. Append the refreshed suggestions to
any prefix of a usable shortest plan. The result still has 3*t*
payments. A shorter continuation would beat the original minimum,
and the original remainder shows how to finish in that many.

Count the **$15 buyers** who have yet to send anything and the
**$15.01 cardholders** who have yet to receive anything. Take the
smaller count. It starts at *t*, ends at zero and can fall by at
most one per payment.

In the completed plan above, each four with both of those people
still untouched has had no payments at all. Each transfer in the
usable column involves at least one of them. The tie-break always
picks the penny plan in an untouched four.

There must be as many untouched fours as the smaller count. If
there were fewer, two fours would have opposite gaps. One would
have only the $10 payment recorded and the other only the $10.01
payment. Group those two paid pairs together, leaving an untouched
four. In the new four, the $10.01 buyer can now pay the earlier
card first under the penny plan. This improves the tie-break, since
the only other changed senders are $15 buyers with higher IDs.

So a suggested payment that fits a usable shortest plan must be in
a four already started. The untouched fours still account for the
whole smaller count after that payment. Only a different choice
can reduce the count.

Exactly *t* changes suffice. Have each $10.01 buyer send that whole
amount to a different $15.01 card. The remaining 2*t* payments
must each clear a card. We tested this route for *t* = 1, 2 and 3
with one bill, using buyer weights proportional to debts and the
public rules API. Each such payment was absent from the current
list. The remaining $10 and $5 suggestions settled the group in
3, 6 and 9 payments overall.

For *t* = 2, we also tried all eight assignments of people to the
two fours and all 720 orders of each usable plan. We queried the
planner once per distinct list of balances, counting choices again
after each transfer. Of 5,760 routes, 1,824 required two different
choices, 3,072 needed three and 864 needed four.

## 2026-12-17 · Research · No suggested pair works at any amount

Four students owe $1, $1.50, $2.75 and $3. Four volunteers can collect
$1.25, $1.25, $2.75 and $3. The [popcorn replays](cases.py) use 4, 6,
11 and 12 scoops at 25¢ apiece. The $1 condition applies to transfers
between members only.

With that minimum, each $1.25 card must be paid in one go. Ada has
only $1. Bea has $1.50 and cannot send the remaining 25¢ elsewhere.
Cal and Dee can each pay one such card. Neither can pay both because
that would leave 25¢ or 50¢ to send.

This leaves debts of $1, $1.50, $1.50 and $1.75. Nobody can split
one. Ivy’s $2.75 must come from the $1 and $1.75. Jay’s $3 must
come from the two $1.50 payments. An independent agent given the
amounts also found this route and the choice of $1.25 cards.

| Student | Who can appear in a five-payment plan | Who must be paid at the $1 minimum |
| --- | --- | --- |
| Ada | Gus or Hal | Ivy $1 |
| Bea | Gus and Hal | Jay $1.50 |
| Cal | Ivy | Gus or Hal $1.25 and Jay $1.50 |
| Dee | Jay | The other small card $1.25 and Ivy $1.75 |

Grouping the people connected by transfers, each set must balance.
Five transfers across eight people require at least three sets.
There are only two possible balanced pairs and no balanced triples.
So the two exact matches are necessary, leaving the $1 and $1.50
buyers to cover the two small cards in three transfers. This
proves the middle column regardless of ID order.

Cal sending Ivy $1 leaves all open balances at least $1 but rules
out exact settlement. Ada sending Ivy $1 allows six transfers. Only
two whole-cent tables with these totals and positive cells of $1 or
more exist, differing by a swap of Gus and Hal. We enumerated them
all. Combining repeated transfers to the same recipient loses nothing
here because no cell can be split again.

### Why this requires at least eight outstanding balances

Within a connected set in a shortest plan, any buyer can pay any
cardholder first in some shortest plan. Send the lesser of the two
balances, then keep clearing at least one person per transfer.
For a set of *k* people that takes at most *k* − 1 transfers, which
the original plan already needed to connect them.

With one set this permits every pair. With two sets, a usable plan
avoiding all shortest-plan pairs would have to send all money across
the two sets. Exchanging their buyers would therefore give two other
balanced sets. They too can settle in the original minimum, starting
with any of the crossing pairs used in the usable plan.

With at least three sets but fewer than eight open balances, each
set has only two or three people. Each has a single buyer or a
single cardholder. Every transfer clears at least one full starting
balance, which must meet the minimum if any direct plan is usable.
Thus the complete separation in the table needs at least eight.

## 2026-12-20 · Research · A penny on a $610 order

Four teams order 16, 14, 18 and 13 bags at $10 each. Every buyer’s debt
differs from every card by at least $5. Ana and Bo owe $300 together.
Ivy and Dee can collect $299.99 between them. A penny from Ana to Eli
lets both sides of that divide settle.

In the [two replays](cases.py) Cy pays Eli first. The rest follow
the current list. Only Ana’s penny requires another means of payment.

| Buyer | Cy starts with $124.99 | Cy starts with $65 |
| --- | --- | --- |
| Ana | Eli 1¢, Ivy $115, Dee $44.99 | Eli $60, Dee $44.99, Jay $55.01 |
| Bo | Ivy $140 | Ivy $140 |
| Cy | Eli $124.99, Jay $55.01 | Eli $65, Ivy $115 |
| Dev | Jay $130 | Jay $130 |

Seven transfers are necessary. A smaller plan on eight people needs
a proper subset of buyers and cards that balances. The whole-dollar
cards are Eli’s $125 and Ivy’s $255. Only their sum is a multiple
of $10 and no buyers total $380. The other two cards have to occur
together to reach whole dollars, so consider the complementary set
without them.

Both columns therefore use the fewest transfers. The first wins the
[tie](../../../design/settlement.md#ties) on the amount from Ana to
Eli. The other column reaches the largest possible minimum payment
because Dee can collect only $44.99 in total. Each person sends or
receives exactly as many transfers as in the first column.

### Can the friends just adjust the amounts?

With fixed balances, keeping all the same pairs in any shortest list
fixes every amount. Take the first payment in its construction order.
At least one person settles, so that person has only that one contact.
The amount is forced. Remove the payment and repeat on what remains.

Thus getting rid of the penny requires changing contacts. To keep
each person’s payment count, at least two pairs must change. Replacing
only one pair would change somebody’s count. The second column meets
this bound by exchanging Ana’s and Cy’s payments to Ivy and Jay.
