# Why a paid instruction can return

## 2026-12-13 · Research · The unpaid list

A shortest direct plan cannot contain a cycle. Alternately adding and
subtracting money around a cycle until an edge vanishes would use fewer
transfers. A cycle-free plan can be executed by settling members with one
remaining edge first.

After any full suggestion is recorded, the rest of the original plan
still works. A shorter remainder would beat the starting minimum once
the paid transfer was added back. A better tie-break would also have won
before payment, since inserting the same transfer into two sorted lists
preserves their order. A repeated pair could be combined to beat the
minimum. This assumes no intervening changes.

All 24 orders in the ticket story held. A separate search covered
balanced groups of five through eight with at least two senders and two
recipients. Each member owed or was due $10, $20 or $30. Starting from
the original ledger each time, we recorded one full suggestion. All
584,736 payments preserved the remaining senders, recipients, amounts
and order.

The December 16 repeat on five members alone covered 600 ledgers and
1,820 payments, also without a change.

## 2026-12-17 · Research · An immediate repeat requires a tie

On $60 of tickets Ana and Bo each owe $30. Cy, Dev and Eli each
advanced $20. After hearing the story through Ana paying Cy $10 and
Bo paying Eli $10, an independent agent expected Ana to pay Dev $20
and Bo to pay Cy and Eli $10 each. That plan ties on length. Ana
paying Cy comes first.

Of all 1,999 positive installments below $20 in the public API, only
$10 brought back Ana’s payment. Otherwise only Bo's line to Eli changed.
No shortest plan immediately after Ana pays can contain the pair,
since combining both payments would beat the original plan. After
Bo’s installment, deducting it from its line preserves a route without
the repeat. Any shorter route containing the pair would contradict
the previous minimum once Bo’s installment was added back.

### How many times can a full payment recur?

Assume every transfer pays some or all of a current suggestion.
Between full payments from the same sender to the same recipient,
neither of them sends or receives anything else. No bill changes.

For *k* ≥ 2 full payments between them, at least **2k + 1** people
must start with a balance. Count the endpoints of the listed payments
and subtract the number of unsettled people. With *n* unsettled people
this difference starts at most *n* − 2, since at most *n* − 1 payments
are needed.

* A partial payment settles nobody and cannot lengthen the list.
* A full payment shortens it by one and settles at most two people.
  The difference cannot rise.
* The first *k* − 1 full payments of the repeated pair settle neither
  person. Each reduces the difference by two.

The difference cannot be negative. If *n* = 2*k*, it must be zero
before the last repeat. Everyone still involved then has just one
partner. The repeated pair must have matching balances. Their starting
amounts must also have matched, since only their payments to each other
changed them. They could have settled separately at the outset, giving
at most *n* − 2 payments in total, one too few to allow that many repeats.

The [matinee](cases.py) reaches three with seven people. Four people
put $30 each on their cards. Ana, Bo and Cy owe $50, $20 and $50.
Cy pays Eli $10 of $20, then Gus $10 of $30, alternating with Ana
paying Dev exactly $10. Nobody uses an old list.

### Reaching the bound for larger groups

Use $10 units. Put *k* + 1 buyers first in ID order, then *k*
cardholders. Set *H* = 2*k*². Within each row list the amounts in
the indicated order.

| Members | Starting amounts in units |
| --- | --- |
| Ana | *k* |
| Next *k* − 1 buyers | 2*k* − 1 down to *k* + 1 |
| Last buyer | *k* + (*k* − 1) × *H* |
| First card | 2*k* |
| Other cards | *H* + *k* + 1 up to *H* + 2*k* − 1 |

Ana pays the first card one unit. The last buyer then pays *H*
units to the largest remaining card. Repeat, stopping after Ana’s
*k*th payment. Each payment by the last buyer is a partial payment.

To see why the list permits this, suppose *r* rounds are complete,
with *r* < *k* − 1. The *r* cards already reduced by *H* match the
*r* largest middle buyers. The first card needs 2*k* − *r*. Ana
owes *k* − *r*.

The last buyer must pay every large card still above *H*. All
other buyers together owe less than *H*. Could each of those other
buyers pay just once with the last buyer paying only the large cards?
For *r* = 0 nobody could cover the first card. For positive *r* two
cards need 2*k* − *r* each and only one buyer matches. Even Ana and
the smallest middle buyer together owe more than that amount.

One additional payment suffices. Ana sends one unit to the first
card, with the next unmatched middle buyer supplying the rest.
This is the earliest possible pair. Every candidate payment is in
whole units because taking the smaller remaining balance preserves
that property. Ana sends her remaining units to the
earliest large card, as do the unmatched middle buyers still owing.
After Ana’s first unit, each of those buyers has just one payment
available in a shortest plan. The first card now needs exactly the
next unmatched middle buyer’s amount. The other reduced cards need
their exact matches too, since Ana can pay the earliest large card.
Every remaining middle buyer can choose that earliest large card
ahead of the last buyer in the tie-break. The last buyer fills the large cards.

The largest card therefore gets more than *H* from the last buyer.
When just one large card remains, Ana also sends one unit to it and
the last buyer still owes it more than *H*. After *k* − 1 rounds
each buyer can pay once, with Ana paying the first card one unit
and the last buyer sending it *k*.

We checked the full lists, each partial amount and final settlement
through the public rules API for *k* = 2, 3, 4 and 5. Including the
remaining suggestions, these routes took 5, 8, 11 and 14 payments.

## 2026-12-17 · Research · A repeat without a tie

In `finale.forty` Bo pays Dev $10, Ana sends Eli $30 and Cy sends
Flo $40. We also swapped the installments in the public API. In
both orders only the second forces Bo to pay Dev again.

| Buyers still owing | Cards still to reimburse |
| --- | --- |
| Ana $30 | Dev $10 |
| Bo $50 | Eli $20 |
| Cy $20 | Flo $40 |
| | Gus $30 |

Each card must receive one transfer to finish in four. Only Bo
can send Flo $40. He has $10 left to pay, so he must also pay
Dev. Ana covers Gus and Cy covers Eli. This is a new payment.
Each buyer pays $60 in total and each card gets exactly its advance.

### Why seven people are needed here

After one full payment and two installments by others, nobody
has settled. Assume the repeated pair is absent after the first
installment and required after the second. The full payment removes
one transfer from the opening minimum *L*. The second installment
must remove at least one more, or simply reducing that line gives
a shortest plan without the repeated pair.

With *n* people, *L* ≤ *n* − 1. Both sides must fit in *n* − 3
transfers, requiring at least three people per side. Six people would
require three exact pairs. The repeating pair would have matched
initially too, giving *L* ≤ 4 (that pair plus three payments for
the other four). That leaves at most two transfers, a contradiction.

The bound concerns the first reappearance being forced. If a tie
already restored the pair in the $60 order, Bo paying Dev $20 after
sending Eli $10 leaves only Ana owing Cy and Eli $10 each.
