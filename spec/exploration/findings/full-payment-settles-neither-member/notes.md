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

## 2026-12-20 · Research · A forgotten dinner between full payments

In `tickets.cy_before_dinner` the first $10 settles neither person.
In `tickets.dev_before_dinner` the first $50 settles Dev. After the
$20 dinner Dev has to pay $10 because he already received the full
$50. Every transfer in both replays was a complete current suggestion.
Neither Ana nor Cy paid for dinner or took a share.

The dinner is what permits a forced repeat here with five people.
The seven-person bound above assumes fixed bills and two installments.
If Ana finishes both payments before dinner is recorded, she stays
settled. In that public API control Bo pays Eli $40 and Dev pays
Cy $10 after dinner.

### Which mistake would the new check catch?

In an isolated process we hid any suggestion whose sender, recipient
and amount already appeared together in the Circle’s payment records.
We left the balance calculation unchanged. All 40 accepted stories
passed, including the [two identical payments](../../../scenarios/payments/test_recording.py).
That story checks recording both transfers. It does not ask for the
second suggestion.

Step 18 in `tickets.cy_before_dinner` caught the missing $10. The
remaining two instructions totaled only $80 against $90 still owed.
The Dev-first control passed. The same mistake failed `seats.ten`
at step 15, `seats.three_times` at step 8 and `finale.forty` at step 16.

### Why an exact match cannot always go first

At step 6 of `finale.forty` and `finale.short`, Bo owes exactly
the $50 Eli can collect. Yet the current list gives Eli all $50 from
Ana. In a separate isolated test we first paired amounts that had
exactly one matching sender and one matching recipient. We then used
the regular search on the remaining balances and sorted the combined
list. All 40 accepted stories passed. Both finale stories caught the
change at step 6, immediately after Bo followed the $10 suggestion
in full. The shortcut changed Ana’s instructions with no intervening
bill or installment.

## 2026-12-20 · Research · Another $10 as soon as Ana records the last one

Ana and Bo owe $30 and $20 for passes. Cy covered $30. Dev and
Eli each covered $10. Bo sends both $10 payments as suggested.
Before he records either, Cy adds $5 for Bo’s drink.

| Moment in `drink.taking_turns` | Ana’s current instructions |
| --- | --- |
| Ana sends Cy $10 | Cy $10, Dev $10 and Eli $10 |
| Bo records Dev’s payment | Cy $20 and Eli $10 |
| Ana records her first $10 and sends Cy another $10 | Cy $10 and Eli $10 |
| Bo records Eli’s payment | Cy $20 |
| Ana records her second $10 | Cy $10 |

The send times come from the story. Only the recording order is
visible in the ledger. Every transfer follows a full suggestion
when sent. The three cardholders collect exactly what they advanced.
With Bo’s entries interleaved the group makes six transfers.
Waiting for both in `drink.wait` takes four.

For a separate public API control, Ana sent each of Cy, Dev and
Eli $10 before Bo recorded either payment. Dev and Eli each had
to forward $10 to Cy. Bo sent Cy the last $5. That took eight
transfers totaling $75.

### Which check catches an immediate repeat?

We simulated hiding a suggestion if the last accepted change was
a payment with the same sender, recipient and amount. The first
ten stories here and all 40 accepted stories passed. Five of the
188 existing research stories caught it in other situations.
Step 13 of `drink.taking_turns` catches the missing $10 as soon as
Ana records her first transfer. The waiting control passes.

### Why the number of people can be smaller

The seven-person bound for three repeats above assumes that each
payment still matches a suggestion in full or in part at entry.
Here Bo records payments to people missing from his current list.

For *k* copies of the $10 instruction, use two buyers and *k* cards.
Ana owes $10 times *k*. Cy is due that sum. Bo owes $10 for each
other card, and each is due $10. Bo pays all of them before the
drink goes in. Put Ana first among buyers and Cy first among cards.

Once Cy adds the drink, he needs more than either buyer owes.
He needs two payments and each other open card needs one.
Bo paying Cy his entire debt leaves Ana exactly $10 to send Cy
and $10 per remaining card. That meets the minimum count and gives
Ana the smallest possible payment to Cy, so it wins the tie.

Each time Ana sends Cy $10, Bo records one more of his earlier
payments just before she records hers. This removes one card and
restores the same $10 difference between Cy’s credit and Bo’s debt.
The last time, only Cy is left. Ana pays him $10 and Bo pays for
his drink. This needs increasingly many delays as the group grows.

The public API gave these lists and final settlement in 56 trials
with two through eight cards, drink prices of 1¢, $5, $10 or $15.20
and Bo’s entries in either increasing or decreasing card ID order.
