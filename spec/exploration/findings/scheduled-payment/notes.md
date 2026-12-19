# What payment timing can cost

The theatre order isolates the effect of bank delays. The smaller
ticket, equipment and workshop stories below isolate the effect of
one instruction that someone can no longer cancel.

## 2026-12-17 · Research · How much delay the theatre order needs

List numbers in [the replays](cases.py) count recorded arrivals.
We checked each $100 transfer against its submission list and the
sender’s last outgoing payment. In `tour.delayed`, 3, 4, 2 and 4
transfers respectively waited through zero, one, two or three arrivals.
Every sender still owed at least $100 on arrival.

| Organizer | Receives from | Forwards to |
| --- | --- | --- |
| Hal | Ana, Bo | Kim |
| Jo | Cy, Dev, Eli | Kim, Lee |
| Kim | Jo, Flo, Hal | Lee, Ivy |
| Lee | Kim, Jo | Ivy |
| Ivy | Kim, Lee | Gil |
| Gil | Dev's $1 test and Ivy | Nobody |

Each name stands for $100 except the test. Before the test the two
$101 balances must match. Afterwards, list senders once per $100 owed
in ID order. Match those slots in order to the open cards. This pays
each card once and wins the tie-break.

We tried each $100 instruction available since the sender’s last
payment within the delay limit. Identical balances and eligible lists
shared results. With six buyers and six organizers we checked all
924 role orders and 30 different-rank fee assignments per order
(27,720 starts). Same-rank fees preserve the list after the test.
With at most two intervening arrivals the maximum was $1,101. At
three we stopped upon reaching $1,301.

For arrivals in submission order we repeated all 27,720 starts with
nondecreasing list numbers. Taking the earliest eligible list for each
pair preserves all later choices. The maximum was $1,101 regardless
of wait. At most six senders can be pending, so only five payments
can land first. A separate simulation queued current instructions and
posted the oldest. All 7,103 initial queues across the 30 fee positions
with buyers first gave the same maximum overall.

## 2026-12-17 · Research · One intervening arrival

In `tour.one_between` ten $100 transfers wait through one arrival.
The last uses the current list. Including the test, twelve payments
move $1,101. This is as high as one intervening arrival allows.

Start with nobody waiting, fixed bills and at most one pending transfer
per sender, no larger than the suggestion at submission. Money received while
waiting increases the sender's debt. Paying therefore cannot turn the
sender into a creditor.

Let *S* be the total initially due. An excess payment to a recipient
can be no larger than the credit covered since submission. With one
intervening arrival, each cent covered can be counted twice at most.
Only the next payment could count it again. The last creditor cannot
be overpaid since that would leave debt with nobody to collect.

Subtract that creditor’s initial credit from twice *S*. Here it is at
least $100, so at most $1,102 can move. The $1 test followed by $100
payments makes **$1,101** the attainable maximum.

For *n* seats at $100, place all buyers before all organizers by ID.
Buyer 2 owes the $1 fee on card 1. Buyer 1 queues $100 to card 2 before
the test. After the test buyer 2 also queues $100 to card 2. Send in
order from buyers 1 through *n*, then cards 2 through *n*. Each card
except 1 gets paid twice. Card 1 gets the last $100.

To see why, each overpaid card joins the end of the sender list.
While at least two cards remain open, the first sender matches card 1 and the
second matches the next open card. The second queues just before the
first payment lands. The final payment uses the latest list. The public
API confirmed this for two through six seats. The total is $1 plus
(2*n* − 1) lots of $100, approaching twice the price.

### Two intervening arrivals can exceed twice the price

With at most *d* intervening payments a cent of covered credit
can account for at most *d* extra cents by the same argument.
The bound for one does not hold for two, even with just one test.

For seven buyers and seven cardholders in the earlier equal-seat
search, we checked all 3,432 arrangements of the two roles and
42 different-rank fee assignments per arrangement, stopping at
the end of all 144,144 starts. At two intervening payments the
largest total was $1,301 on $701.

Here is a larger counterexample from the tie-break itself.
Take 11 buyers B1 through B11 followed in ID order by organizers
C1 through C11. Each owes or covered $100, except B1 and C4 at
$101. Arrival 1 is B1 paying C4 the $1 test from list 0. Read
each row left to right. Parentheses give the number of payments
already recorded **when queued**. Each arrow moves $100.

| Arrivals | First | Second | Third |
| --- | --- | --- | --- |
| 2–4 | B2 → C1 (0) | B4 → C3 (0) | B1 → C1 (1) |
| 5–7 | B3 → C3 (2) | B5 → C5 (3) | B6 → C5 (4) |
| 8–10 | B7 → C5 (5) | B8 → C6 (6) | B9 → C6 (7) |
| 11–13 | B10 → C6 (8) | B11 → C7 (9) | C1 → C7 (10) |
| 14–16 | C3 → C7 (11) | C6 → C8 (14) | C5 → C8 (13) |
| 17–19 | C7 → C9 (16) | C6 → C9 (15) | C5 → C2 (18) |
| 20–22 | C7 → C10 (17) | C8 → C10 (19) | C9 → C11 (20) |
| 23–24 | C10 → C11 (21) | C11 → C4 (23) | |

We checked all 23 transfers by the slot rule above, including delays
and sender balances. The result is **$2,301 on $1,101**. This is an
arithmetic check. The smallest such group remains open.

### Submission order alone does not prevent doubling

Use 14 seats. Put B1 through B14 before C1 through C14 in ID order.
B1 owes $101 and C4 covered $101. Queue B1's $1 test to C4 followed
by the first two transfers below, all before the test arrives. When
each payment arrives, queue the next $100 transfer from the refreshed
list until there are none left to queue. Post in submission order.
Read each row left to right.

| First | Second | Third | Fourth | Fifth |
| --- | --- | --- | --- | --- |
| B2 → C1 | B4 → C3 | B1 → C1 | B3 → C3 | B5 → C5 |
| B6 → C5 | B7 → C5 | B8 → C6 | B9 → C6 | B10 → C6 |
| B11 → C7 | B12 → C7 | B13 → C7 | B14 → C8 | C1 → C8 |
| C3 → C8 | C6 → C11 | C5 → C9 | C7 → C11 | C6 → C9 |
| C8 → C13 | C7 → C10 | C9 → C13 | C8 → C10 | C11 → C14 |
| C13 → C14 | C5 → C2 | C10 → C4 | C14 → C12 | |

The result is $2,901 on $1,401. Every $100 payment except the first
waits through exactly two other arrivals. We checked each instruction
by the same ID-order argument as for 11 seats and separately simulated
the queue from submission through settlement. This larger example
uses arithmetic checks only. It gives no minimum group size.

## 2026-12-17 · Research · Why a late buyer changes other senders’ recipients

In the $501 `matinee` stories, Eli's transfer always arrives sixth.
Only his submission time changes. After the fifth arrival the list
says Eli pays Ivy, Hal pays Kim and Jo pays Lee. Hal queues now.

| Eli queued on | Eli pays | Jo now queues | Kim has to forward | Total |
| --- | --- | --- | ---: | ---: |
| List 1 | Lee | $100 to Kim | $100 to Ivy | $801 |
| List 5 | Ivy | $100 to Lee | $0 | $701 |

Paying Lee removes the **first** sender and the **last** recipient.
Every remaining sender moves up one card in the list. Jo gets Kim
just as Hal did before. Paying Ivy removes the first person on both
sides and leaves the other pairings intact. We checked each $100
transfer against its submission list and the sender’s previous
payment, including both organizers paying Kim.

## 2026-12-17 · Research · Larger orders with overtaking

### Why the ratio can grow without bound

Every payment after the $1 test is a full $100 instruction at
submission. One transfer per sender may be pending. Both order size
and delay can grow, and payments can overtake others.

### Set up enough late buyers

Choose an integer t ≥ 2 for how many people will pay the same card
in a round. Write w = (t − 1)², h = t(t − 1) and R = wh. Put 5R
buyers in ID order followed by 5R organizers, one card each. Each
seat costs $100. Buyer 1 owes the $1 fee, charged to card 4R.

1. Before buyer 1’s $1 test arrives, each even-numbered buyer
   through 4R queues $100 to the preceding odd-numbered card.
   Buyer 1 and card 4R must match at $101, so these are current.
2. After the test, all balances have magnitude $100. Each odd
   buyer through 4R queues to their own numbered card. The last R
   buyers also queue to their own numbered cards.
3. Post the first 4R buyers’ $100 payments. The odd cards there
   have $100 too much each. The even cards still need $100 each.
   The last R buyers’ payments stay queued.

### Repeat the five-seat shift

Run *h* rounds. With *s* late buyers still waiting, the first 4R
organizers have R + *s* open cards and R + *s* units of debt. Both
start at 2R. Match $100 sender slots to open cards in ID order.

Each organizer owes at most *t* − 1 units. Take the first *wt*
indebted organizers and divide them into *w* consecutive groups
of *t*. There are enough because *wt*(*t* − 1) = R. Each group
targets the card matched to its first slot. These targets are distinct
and among the first R + *s* cards because only *s* buyers precede
the organizers and the selected organizers occupy at most R slots.

1. Queue each group’s first sender. Release *w* late buyer payments
   one by one. Each removes a sender before all organizers and a card
   after every target. Each organizer moves up one slot.
2. An organizer initially *d* slots behind the group’s first queues
   to the same target after *d* releases. Everyone gets a turn since
   *d* ≤ (*t* − 1)² = *w*.
3. Post the queued organizer payments. Each target now owes *t* − 1
   units. Targets began as creditors, so no sender has two transfers
   pending. Both the open count among the first 4R and *s* fell by *w*,
   preserving the conditions for the next round.

After h rounds all R late buyers have paid and R cards still need
$100. Clear those using the current list, one transfer at a time.
The buyers sent 5R units, the rounds added tR and the last cards
needed R. The price is $1 plus 5R lots of $100. Total movement is
$1 plus (t + 6)R lots of $100. The ratio grows without bound.

### Checks and limits

The five-seat replay uses the shift once with two forwarding
organizers. We also tested one round with three forwarding organizers
through the full rules API. Eight buyers cover $801. The first six
double up on odd cards, the last two pay late and three organizers
pay one card. The final total is $1,301 including the test. Both
small checks used the public planner at each arrival.

For the full construction we simulated t = 2 through 7 and t = 10.
We checked queued payments against the sorted slot lists, at most
one pending payment per sender, balances at arrival, the closing
plan and total moved. At t = 10 the group has 36,450 buyers and
as many cards. It moves $11,664,001 on $3,645,001 of tickets. One
payment waits through 108,539 other records. These large checks
use arithmetic. We did not run the full planner at these sizes or
test whether a deployed system could support such large Circles.

## 2026-12-13 · Research · Mixing old and new instructions

In `tickets.scheduled_and_refreshed`, Dev covered Ana’s $100 ticket
and Cy covered Bo’s $200. Bo pays Cy half and schedules the rest.
An independent agent expected Ana to pay Dev and the bank to pay Cy.
That works in `tickets.keep_scheduled_recipient`. Instead the refreshed
two-payment tie sends Ana to Cy. When the bank pays, Cy owes Dev $100.
The other `tickets` stories vary posting time, cancellation and member IDs.

An installment leaves the old plan feasible after reducing the amount.
Adding the installment back to any new plan costs at most one transfer.
If the original pair still appears, increasing that leg in both plans
preserves the count and tie-break. The old plan must therefore win with
only that amount reduced.

If the new plan is shorter, it must drop that pair. When this sender alone
finishes the old list, the former recipient must forward exactly the unpaid
part of that leg. Even an equally short plan can cause forwarding.

With two senders before two recipients by ID, we tried all 344 balanced
groups with amounts from $10 through $80 in $10 steps. One sender made
a partial payment in $10 steps and finished the old plan. The other
followed the new one. Of 2,184 installments, 350 changed the other
sender’s recipients. Another 70 caused forwarding through amount changes
alone. These are counts on that grid.

## 2026-12-17 · Research · When no tie-break helps

Before the equipment replay an independent agent expected Ana to keep
both recipients and Bo to make up his missing penny to Cy. The agent
was unsure how Ana’s instructions would change.

Bo and Ana owe $119.99 and $120. Both originally pay Cy $20.
After Bo sends Cy $19.99, Cy still needs $20.01, Dev $99.99 and Eli
$100. To finish in three payments each must receive exactly one. The
only way Bo can send his remaining $100 is to pay Eli. That leaves
Ana to pay Cy and Dev. Member order matters for the opening plan,
but cannot prevent this change once Bo has paid that amount.

For each cent from 1¢ through $20 sent by Bo to Cy, we recorded Ana's
refreshed payments, Bo’s scheduled $99.99 to Dev, then the remaining
suggestions. All 2,000 runs settled. The `equipment` stories bracket
the change at $19.98, $19.99 and $20.

| Bo sends Cy | Ana’s other recipient | After the bank payment | Recorded payments | Gross sent |
| --- | --- | --- | ---: | ---: |
| $0.01 to $19.98 | Eli | Bo pays Cy the shortfall | 5 | $239.99 |
| $19.99 | Dev | Bo sends Eli 1¢ and Dev sends Eli $99.99 | 6 | $339.98 |
| $20 | Eli | Everyone settled | 4 | $239.99 |

## 2026-12-17 · Research · One unexpected payment adds at most two transfers

Compare the current plan with one unexpected transfer followed by a
fresh plan. Each connected component of the original plan balances
independently, including settled people on their own. A component of
*s* people needs at least *s* − 1 transfers to connect them. Joining
the sender’s and recipient’s components adds at most one necessary
transfer, since clearing a balance per payment settles the combined
group in at most its size minus one. Add the unexpected transfer itself.

Gil reaches that group bound but personally goes from zero transfers
to four. In `tools.cancelled` the group pays $150.01 in six transfers.
In `tools.sent` Bo's $70 arrives after Ana pays Gil. The group moves
$220.01 in eight payments. Gil has to pay every other cardholder.

For *k* ≥ 2 other cards at $20 each, use ID order Ana, Bo, those cards,
Gil. Set *A* = $20 × *k* − $10. Gil covers *A* plus 1¢. A split of
(2*k* − 1) to 2*k* gives Ana *A* and Bo $20 × *k* plus 1¢.

- Ana cannot cover Gil or make *A* with whole $20 cards. Splitting
  the earliest $20 card equally wins the tie. Ana covers the other
  small cards and Bo covers Gil.
- After Bo sends Gil 1¢, only Gil can take Ana’s *A* in a plan that
  pays each card once. Bo now owes the small cards.
- If Bo’s scheduled *A* arrives after Ana pays Gil, Bo owes only $10.
  Gil must contribute to every small card, making *k* transfers.

For *k* = 2 through 9 the public API confirmed the opening list,
the penny, Ana’s refreshed payment and both finishes. Cancelling took
*k* + 2 payments. The other route took *k* + 4 and moved an extra *A*.
