# Cabin review

## 2026-12-12 · Review · Recording order and changed recipients

In this example Ana sees the original suggestion to pay Cy $100. Bo sees
the same recipient after Dev corrects the bill. The comparison varies
which payment is recorded first and which plan the other sender follows.

| First entry | Other sender uses the earlier instruction | Other sender follows the plan after that entry |
| --- | --- | --- |
| Ana pays Cy $100 | Bo pays Cy $100. Cy owes Dev $100 and Ana owes Dev 1¢. | Bo pays Dev $100. Ana owes Dev 1¢. |
| Bo pays Cy $100 | Ana pays Cy $100. Cy owes Dev $100 and Ana owes Dev 1¢. | Ana pays Dev $100.01. Everyone settles. |

The [replays](cases.py) show that entry order alone leaves the same
obligations when both pay Cy. In the first row, Bo following the refreshed
plan produces exactly the entries of the original-plan control. The ledger
can verify the updated suggestions and transfers, but cannot distinguish
what Bo saw or when he sent the money that day.

After Bo records first, Ana's suggestion is the same as immediately after
the correction. A comparison against only the group's previous plan would
miss the change from Ana's perspective. If both have already paid, even a
warning on reopening the app would come too late.

The earlier review of partial payments concerned a tie between equally
short plans. Here, retaining the original recipients after the edit would
cost another payment.

## 2026-12-17 · Research · One person receives the whole order

No buyer sends the wrong amount. The three orders cost $99.99,
$100 and $100.01. On Ana’s $99.99 order, Dev’s contribution rises
twice by 1¢, first at Eli’s expense and then at Flo’s. The other
two bills never change.

| Saved list | Dev can collect | Eli can collect | Flo can collect | Who should pay Dev |
| --- | ---: | ---: | ---: | --- |
| Original | $99.99 | $100 | $100.01 | Ana |
| First correction | $100 | $99.99 | $100.01 | Bo |
| Second correction | $100.01 | $99.99 | $100 | Cy |

Three payments are sufficient and necessary. Each buyer must pay one
cardholder in full. Every amount has just one match on each list, so
no tie-break is involved. Before replay, an independent agent predicted
all $300 going to Dev if the planner matched equal amounts.

The [club replays](cases.py) assume all three payments precede any
recording. The public API tried 27 list assignments with reuse, all
six recording orders per assignment, then the remaining suggestions.
Only `club.three_lists` reached $499.99 in all six orders. The final
list alone moved $300. The original left Eli and Flo owing Dev 1¢ each.

### How much can pass through one person?

Give *n* buyers and *n* cardholders matching amounts in 1¢ increments
starting at *n* cents or more. Each card covers its matching order
except for exchanging 1¢ between the first card and each other card
on their respective orders. On the first order reassign those pennies
to the first card in ascending order of the other cards’ contributions.

Each edit swaps adjacent credits. Every buyer in turn sees an exact
match with the first cardholder. With no intervening recorded payments
they can all pay that person, who retains only the largest credit.
It is less than twice the average, so the fraction forwarded can
approach the entire price as *n* grows.

## 2026-12-20 · Research · When only some buyers check again

Six members buy 450 prints at $1 each. The group corrects one dollar
from Hal’s card to Gus’s before anyone pays. Ivy’s $170 stays the same.

| Card | Original buyers | After the correction |
| --- | --- | --- |
| Gus | Ana $40 and Bo $80 | Cy $70 and Eli $51 |
| Hal | Cy $70 and Dev $90 | Ana $40 and Flo $119 |
| Ivy | Eli $51 and Flo $119 | Bo $80 and Dev $90 |

Six transfers suffice only if each buyer pays one person. The only
subsets totaling $120 and $160 are the original pairs for Gus and
Hal. The same holds for their new $121 and $159. That forces both
lists, even the change for Ivy.

In [the print replays](cases.py) Flo always sends Ivy $119. The other
five check just before paying, in order from Ana through Eli. If Flo
goes last, Ivy has already collected $170. If Flo goes first, Ana
splits her $40 between Gus and Hal. Eli’s $51 finishes Ivy’s credit.

### Does it matter who has the screenshot?

I tried all 64 choices of who uses the original list in all 720
orders of buyers. Each buyer finishes before the next one starts.
Buyers without screenshots check again before each payment.
I recorded every payment immediately through the public API, reusing
results for identical balances, buyer and choice of instructions.
All 46,080 runs reached zero debt for the six buyers. The cardholders
then settle any excess among themselves.

For **each of the 62 mixed groups**, letting everyone who checks
again go first leaves $29 to $170 for cardholders to forward. Even
if only one buyer has a screenshot and goes last, that buyer’s whole
payment goes to somebody already settled. Sending an update to more
buyers can therefore make the outcome worse if some pay from it
before the others get it.

In the reverse order, the amount to forward is at most $1. Only Hal
could collect too much from the original list, and his credit fell
by just $1. The later buyers only pay people with remaining credit.
If everyone checks or everyone keeps the original list, the amounts
to forward are $0 and $1 respectively.

These bounds concern this order. People must know whom to wait for
to coordinate the sequence. The ledger alone cannot tell them.

## 2026-12-20 · Research · When the screenshot users finish first

The $1 ceiling above has a more general explanation. Suppose some
people follow a single old list and **record all their transfers
before anyone acts on the fresh list**. Each old line can be paid
once. The group then follows the refreshed list to settlement.
Assume no further changes except payments.

The cash moved after the correction lies between two amounts.

* If everyone refreshes at once, they send exactly the current debts.
* If everyone finishes the old list, they send the unpaid old amounts
  plus whatever it takes to settle the correction alone.

### Counting the excess

Start from balances just after the correction. For each sender on the
old list, count how much they send above that revised debt. For
each recipient, count how much they receive above that revised
credit. If a sender no longer owes anything, count every dollar
they send. Likewise for a recipient with nothing left to collect.
The sum of these excesses is exactly the extra cash moved compared
with refreshing at once.

To see this, follow the group's total debt. Every dollar a sender
puts toward their debt reduces it by a dollar, until they reach zero.
Every dollar a recipient gets above their credit adds a dollar of
debt. On a single old list nobody both sends and receives. After
those transfers, the refreshed plan moves exactly the debt left.
Using more of that old list can only increase or preserve the excess.

In `prints.flo_first`, Flo owes $119 and Ivy can collect $170.
Neither exceeds their balance. Even the entire old list would exceed
only Hal’s credit, by $1. In `prints.flo_last` the refreshed payments
start before the old payment arrives. The ceiling no longer applies.

### Counting transfers

For whole lines, adding one more old payment before the switch can
increase the final count by zero, one or two. Consider a shortest
plan before that payment. Each connected set of *n* people in the
plan can settle in *n* − 1 transfers. That many are needed to
connect them, and each step clears at least one balance with two
on the last step. Count anyone already settled as a set of one.

The two parties to the old payment belong to at most two sets.
Together those sets still balance afterward, so settling them as
one can cost at most one extra transfer. Include the old transfer
itself and the increase is at most two.

Conversely, draw the old payment and the plan afterward. Each
connected set could also have settled before that payment using
at most as many lines. This rules out a smaller count.
The [ski club](../late-rental-bill/notes.md) shows why an old
payment that fits both balances can still cost two transfers.
