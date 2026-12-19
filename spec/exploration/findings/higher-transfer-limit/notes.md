# Which limits and orders change the payment count?

## 2026-12-17 · Research · Counting orders

Using the [replay IDs](cases.py), branch on each suggested transfer,
record the smaller of the suggestion and the limit through the public
rules API, then repeat until settled. Count each sequence once. Reuse
counts at identical balances after checking the lists agree. Compare
with dividing each opening suggestion into the fewest allowed payments.

### Festival passes

| Limit | Bo pays Dev first | Either buyer pays Cy first |
| --- | ---: | ---: |
| $75 | 4 | 4 |
| $75.01 through $112.49 | 5 | 4 |
| $112.50 through $149.99 | 4 | 4 |
| $150 | 3 | 3 |

Across 7,501 limits, all 112,497 completed branches agreed with the
table. Each limit counts separately. The rows had 9, 18, 12 and 6
branches per limit respectively. The results depend on both member
order and the choice to send the full permitted amount each time.

At $112.50, Bo can send his remaining $112.50 to Cy in a single
transfer. At $112.49 the remaining $112.51 needs two. Four transfers
are the minimum possible at a $100 limit because Bo alone has $225 to
send and Ana must pay at least once.

## 2026-12-17 · Research · When no order helps

The first search found no counterexample on its $50 grid with a $100
limit, two to four people per side and totals through $1,000. In a
smallest counterexample no opening suggestion fits the limit and every
first installment changes another instruction. Otherwise remove that
payment and solve the smaller instance. Adding it back would preserve
the opening plan’s count and tie-break.

Of 155,425 ordered lists with every balance over $100, 1,519 passed
the second filter. Each had a refreshed route matching or beating
the opening count. Requiring each sender to finish in turn gave the
same conclusion through $750 excluding four against four. That check
only removed senders able to finish in one full payment and tracked the
active sender. Finer amounts change the answer.

### Tickets

At a $75 limit the three families need at least 2, 3 and 6 transfers
for $125, $200 and $400. Splitting the opening plan achieves 11.
Always sending the maximum on refreshed lists takes 12 across all
665,280 orders (817 unsettled states, 2,736 transitions). Vary only
the first payment and keep the same limit thereafter.

| First transfer | $75 first, 12 total | $74.99 first, 11 total | $74.99 first, 12 total | $74.99 first, 13 total |
| --- | ---: | ---: | ---: | ---: |
| Ana to Gus | 207,900 | 75,600 | 0 | 0 |
| Bo to Gus | 207,900 | 113,400 | 0 | 0 |
| Cy to Dev | 83,160 | 0 | 200,520 | 272,160 |
| Cy to Eli | 83,160 | 75,600 | 0 | 0 |
| Cy to Flo | 83,160 | 0 | 109,560 | 712,800 |

A penny under the limit can also hurt. Sending Dev or Flo $74.99
leaves $75.01 of their $150. Changing the limit itself for **all**
transfers is different. At $74.99 all 7,207,200 orders took 13.
At $75.01 all 415,800 took 11.

Of 72 arrangements of the three buyer and four card amounts (two
cards identical), splitting the opening plan always took 11. With
refreshed lists 26 arrangements always took 12, 26 always took 11
and 20 allowed either.

## 2026-12-17 · Research · A one-cent peak at the school fair

At the school fair Ana, Bo and Cy buy 17, 20 and 8 vouchers at
$10 each. Dev, Eli, Flo and Gus cover $140, $60, $160 and $90.

The original suggestions have Ana and Cy each sending Flo $80.
Ana sends Gus $90 as well, and Bo reimburses Dev and Eli. At any
whole-cent limit from $46.67 to $53.33, splitting these amounts
into installments takes 11 transfers. The four cardholders need
at least three, two, four and two receipts respectively, so no
plan can beat that count.

When Ana sends Flo $50, Flo still needs $110. Together with Gus’s
$90 that now matches Bo’s $200. A five-payment plan can start with
Ana paying Dev, whose ID comes before Flo’s. All five pairs change.
Ana now has two $60 suggestions, each requiring two payments. She
ends up sending five times. At $49.99 or $50.01 her first payment
leaves just the rest of her $80 to Flo and the $90 to Gus. She
finishes in four.

For each of the 667 limits we counted all sequences separately.

| Limit | Finish in 11 | Finish in 12 |
| --- | ---: | ---: |
| $50 | 0 | 1,316,700 |
| $47.50 | 383,400 | 100,800 |
| All 665 other limits in range | 415,800 | 0 |

At $50, every opening choice changes the plan beyond subtracting
the installment. We checked 2,336 transitions from 675 distinct
unsettled balance lists. At $47.50 no opening choice changes the
plan that way, but later payments can. For instance, starting with
Ana paying Gus always finishes in 11. Starting with Ana paying Flo
allows either count.

## 2026-12-17 · Research · When no opening pair works

Four families owe $25, $75, $125 and $150 for ski rentals. Four
cardholders need $50, $50, $125 and $150. Assume direct payments,
without sending more than anyone owes or is due. Keep the IDs in
[cases.py](cases.py).

### With no limit

The five suggestions put Ana and Bo with Eli and Flo, Cy with Gus
and Dev with Hal. Swapping the two $50 cards gives the only other
five-payment plan.

To see why, connect people who pay each other. Eight people linked
by five payments leave at least three separate groups. Each must
balance. At least one group has just two people, so either the two
$125 amounts or the two $150 amounts match up. With either pair
removed, there is no balanced trio among the remaining six. They
must include a second matching pair. That leaves $25 and $75 to
cover two $50 cards in three transfers.

### With a limit from $100 to $124.99

Six payments require each family to make exactly one, one, two and
two payments respectively. Likewise the cards must receive exactly
one, one, two and two. Ana and Bo cannot cover either $50 alone.

* Ana's $25 must go to Gus. Hal would still need $125 in one payment.
* Bo must pay Hal $75. Gus needs exactly $100 in one payment.
* Cy and Dev must each cover one $50 card. Neither owes exactly $100,
  so neither can cover both. Cy's remaining $75 finishes Hal and
  Dev's remaining $100 finishes Gus.

These payments work, and swapping the two $50 cards is the only
choice. Neither version uses **any** pair from **either** five-payment
plan. The same reasoning rules out six at $99.99 because Dev cannot
send $100. At $125 the opening list works in six by splitting just
Dev's payment. At $99.99 that list works in seven.

### One departure from the list at $100

We tried both six-payment plans in all 720 orders apiece. After
the first transfer we compared each next payment to the current
public rules suggestions for those balances, capped at $100. In
80 of the 1,440 orders the last five payments all followed that
advice. Forty began with Cy paying Hal $75, forty with Bo paying
Hal $75. In the replay, Dev's $100 installment to Gus changes
Ana's suggestion from Eli to Gus at just the right time.

For comparison, taking the maximum toward any current suggestion
from the start took seven transfers in all 1,260 orders at $100.
The six-payment restriction concerns these balances and this
external limit. The product minimizes payments without a limit.
