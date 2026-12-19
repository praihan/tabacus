# How much money must pass through other members?

## 2026-12-17 · Research · Cheapest routes at the minimum payment count

Each buyer owes $40 for a kit. Each organizer except the last puts
$39.99 on a card. The last covers the rest. We require whole-cent
transfers of at least $1 and allow forwarding.

No proper nonempty subset balances. Unequal counts of buyers and organizers
leave at least $39.97 outstanding. Equal counts leave one to three cents.
The transfers must connect everyone. Using one fewer payment than
people therefore gives a tree. Cutting any link divides the group
in two and forces that transfer's amount and direction. It must
cover exactly the net balance on either side of the cut.

We enumerated all labeled trees using Prüfer sequences, removed leaves
to find those amounts and discarded any tree with a transfer below $1.
We counted each set of transfers once regardless of payment order.

| Kits | Trees | Meet minimum | Cheapest total | Trees at that total |
| --- | ---: | ---: | ---: | ---: |
| 2 | 16 | 8 | $119.99 | 1 |
| 3 | 1,296 | 432 | $199.96 | 3 |
| 4 | 262,144 | 62,464 | $279.92 | 36 |

The search stopped at four kits. The [four-kit replays](cases.py) compare
a cheapest tree to eight direct payments.

### Almost twice the purchase

For *k* buyers and *k* organizers, take the same $40 price, put $39.99
on all but the last card and the rest on that card. Up to 100 kits,
any proper nonempty part of the group with equal numbers on both sides
has an imbalance of 1¢ through 99¢. It cannot be separated from the
rest by just one payment meeting the minimum. Every transfer in a
shortest tree must therefore be at least $40 less (*k* − 1) cents.
Paying everything through the last cardholder shows such a tree exists.

At 100 kits, 199 transfers move at least 199 × $39.01, or $7,762.99,
for a $4,000 order. One more payment lets everyone settle directly.
Have the first buyer send $20 to the first card and $20 to the last.
Each next buyer covers the remainder of the previous card and applies
the rest of their $40 to the next card. Even the smallest transfer is
$19.01. The 200-person example follows from the counting
argument alone. We did not run it through Casebook.

## 2026-12-17 · Research · When forwarding is unavoidable

Four buyers owe $2.98 each for club badges. Gus and Hal each paid
$3.97 and Ivy paid $3.98. Every open balance exceeds twice the
bank's $1 minimum. Assume whole cents and no fees.

A buyer paying directly can send $2.98 once or split it in two,
giving neither person more than $1.98. Two split payments fall short
of even the smallest card by a penny. A card getting a whole $2.98
still needs at least one more payment, and cannot take two whole
shares. If *k* buyers send their whole shares, the cards need at least
9 − *k* receipts. The buyers can make at most 8 − *k* payments.

| Price | Payments | Money sent | What changes |
| --- | ---: | ---: | --- |
| $11.92 | 6 | $13.91 | Hal collects $5.96 and sends $1.99 to Gus. |
| $11.92 | 7 | $12.92 | Ada sends Bea $1 and Bea pays $3.98 in all. |
| $11.93 | 6 | $11.93 | Ada owes $2.99 and Hal can collect $3.98. Nobody forwards money. |

The middle row moves the least possible at the lower price.
Beyond the order total, every dollar sent by a cardholder or
received by a buyer adds to the money moved. At least one such
transfer is necessary. The table assumes forwarded money arrives
before the next person sends it on.

At either price, one, two or three buyers owe strictly more than
zero, one or two cards respectively and strictly less than the next
card count. No proper subset balances. Six payments therefore require
a tree. Using the same leaf calculation as for kits on all 16,807
labeled trees at each price gave the following counts.

| Price | Meet the minimum | Cheapest total | Trees at that total |
| --- | ---: | ---: | ---: |
| $11.92 | 8,103 | $13.91 | 24 |
| $11.93 | 9,955 | $11.93 | 12 |

Even $2.99 each can leave no direct finish. Seven equal buyers owe
$20.93 in all. Four cards covered $3.99 each, the fifth $4.97.
Two split payments reach at most $3.98. The same argument requires
15 − *k* receipts against 14 − *k* possible payments. Adding one cent
to the last card gives the first buyer a $3 share. The public rules
API now suggests ten direct payments, all at least $1. We checked
both prices there and kept the smaller group in Casebook.

## 2026-12-17 · Research · Why $3 guarantees a direct route

For a $1 minimum, the $2.99 example above is as high as this barrier
can go. Assume any buyer can pay any cardholder and every open balance
is at least $3 in magnitude. This construction uses whole cents. It
guarantees a plan without forwarding, with no promise about length or
which plan Tabacus suggests.

1. Draw two strips of the same length, one cent per unit. Divide the
   top strip into buyers' debts and the bottom into card amounts, in
   any order. Each overlap is a payment from that buyer to that card.
2. Mark each overlap below $1. It starts at a division on one strip
   and ends at a division on the other, since divisions on the same
   strip are at least $3 apart. Its immediate neighbors are both over
   $2. One shares its buyer and the other shares its card.
3. Add $1 to every marked payment. Take $1 from each adjacent payment
   to cover the increase for the buyer and for the card. When one
   payment borders two marks, apply the following rule to it just once.
   * If one mark shares its buyer and the other shares its card,
     subtract $1 in total. This covers the increase on both sides.
   * If both share its buyer or both share its card, subtract $2 in
     total. The payment spans an entire segment of the other strip,
     so it was at least $3.
4. Every payment is now at least $1. Every increase for a person has a
   corresponding reduction. A reduction can also leave someone short
   of their target by whole dollars. Match those remaining dollars in
   any order. The two sides still have equal totals.

For example, debts of $3.50, $3 and $3.50 opposite cards of $3.01,
$3.98 and $3.01 give overlaps of $3.01, 49¢, $3, 49¢ and $3.01.
Both marks share the middle card. The revised amounts are $2.01,
$1.49, $1, $1.49 and $2.01. The middle buyer sends one more dollar to
each outside card.

As a check on the construction, we used a 3¢ minimum and tried every
ordered pair of lists with two through four balances per side, each
at least 9¢, and a common total of 18¢ through 42¢. All 182,195 pairs
preserved the required totals with no payment below 3¢. These were
arithmetic checks independent of the suggestion algorithm.
