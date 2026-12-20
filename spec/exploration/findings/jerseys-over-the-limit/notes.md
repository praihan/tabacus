# Which coaches can pay which cardholders?

## 2026-12-20 · Research · Separating the two lists

### With no limit

Everyone connected by transfers in a set must balance together.
Connecting *n* people takes at least *n* − 1 transfers. Five transfers
among eight people therefore need at least three sets.

No three people balance. The two smallest debts add up to $650,
as do the two smallest credits. Nobody has that balance. All other
sums of two on the same side exceed the largest opposing balance.

That leaves two pairs and one set of four. The only possible pairs
are Ana with Eli for $700 and Bo with Flo for $800. Cy and Dev must
pay Gus and Hal between them. The five suggested transfers achieve
this lower bound.

### With a $500 limit

Ana and Bo must each pay at least twice. Cy and Dev must each pay
once or more. The same lower bounds apply to receipts by Eli, Flo,
Gus and Hal respectively. In six transfers the buyers use all the
available sends and the cardholders all the receipts. Even if the
group allows forwarding, nobody can act as an intermediary.

Cy and Dev must send $300 and $350 in one go. Neither amount fits
Gus or Hal, each of whom gets one payment. Both together would fall
short of either larger card, so one goes to Eli and one to Flo.
Similarly, Ana and Bo must pay one smaller card each. The two smaller
cards together take $650, less than either buyer owes.

Now compare what could remain after the smaller transfers.

| Buyer | Left to send | Cardholder | Left to receive |
| --- | --- | --- | --- |
| Ana | $450 or $300 | Eli | $400 or $350 |
| Bo | $550 or $400 | Flo | $500 or $450 |

Only $450 and $400 match. Ana pays Flo $450 and Bo pays Eli $400.
That fixes all four other transfers. The second [replay](cases.py)
records them. Every pair differs from the five-payment possibilities.

### How far the result holds

For any limit from $450 through $699.99, the same four people need
at least two transfers apiece and this solution fits. Just below
$450 the six-transfer solution stops working. At $700 the first
list can be completed in six by splitting only Bo’s $800.

## 2026-12-20 · Research · A second jersey order

### When sending less first saves a payment

Four coaches order 42, 16, 16 and 20 jerseys at $50 each. The
[bulk replays](cases.py) start with these six suggestions.

| Coach | First list |
| --- | --- |
| Ana | Flo, Gus and Hal $700 each |
| Bo | Eli $800 |
| Cy | Eli $800 |
| Dev | Eli $1,000 |

Eli needs at least six transfers to collect $2,600. Flo, Gus and Hal
need two each. Twelve suffice by splitting every original suggestion
into two payments and sticking to that list.

Both replays take the first line of the latest list and record each
payment immediately. Ana pays Flo first. From the second transfer on,
the sender pays the full suggested amount or $500, whichever is less.

- In `bulk.maximum` Ana starts with $500. She is then due to send
  Eli the remaining $1,600. Bo and Cy send Flo $100 apiece. The group
  makes thirteen transfers totaling $4,700.
- In `bulk.smaller_first` she starts with $200. She sends Flo the
  other $500 next. Nobody changes recipients and the group settles
  in twelve transfers totaling $4,700.

### Can paying in a different order save that transfer?

We tried every choice of current suggestion at every step, always
sending the full amount up to $500 and recording it before looking
again. The public rules API supplied each list and accepted each
transfer. We kept one ledger for each ordered tuple of member balances
at the same depth and counted how many routes reached it. The
[recipient rule](../../../design/settlement.md#recipients) guarantees
that all those routes have the same next choices.

| Transfers already recorded | Distinct balance lists in that layer |
| --- | --- |
| 0 through 4 | 1, 6, 32, 95, 192 |
| 5 through 9 | 287, 344, 348, 308, 234 |
| 10 through 13 | 141, 60, 14, 1 |

All 7,905 choices from the 2,062 unsettled lists were expanded.
None of the routes had settled at twelve transfers. All 10,478,160
sequences reached zero on the thirteenth. This includes every choice
of which coach goes first. It excludes smaller voluntary installments
and following superseded instructions.

We found the example in a targeted sample of 7,244 orders with six
to nine people, seed 2026122023. We varied the limit from 3 to 10
whole units and built orders from separately balanced sets of buyers
and cardholders. The search stopped at the first case where paying
up to the limit in any order needed more transfers than splitting
the opening list. In this example a unit represents $100. The counts
above come from the single $4,700 order.
