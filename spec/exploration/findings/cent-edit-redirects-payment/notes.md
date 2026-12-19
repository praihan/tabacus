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
