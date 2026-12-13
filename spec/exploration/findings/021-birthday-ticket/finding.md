+++
status = "open"
areas = ["payments", "splits", "settlement"]
+++

# Jo is asked to repay her own birthday present

Maya buys Jo a $60 theater ticket. Jo originally agreed to cover it.
For Jo’s birthday, Leo sends $60 directly to Maya. All three agree it
is a gift. Maya records the money she actually received from Leo.

**Member expectation.** A fresh model expected everyone to be settled.
It wanted to keep the ticket recorded as Jo’s, the merchant payment as
Maya’s, and the bank transfer as Leo’s. It expected no transfer from Jo.

**Design and replay.** The payment settles Maya. Because Jo still bears
the ticket cost, the next suggestion is **Jo pays Leo $60**. This is the
right result if Leo lent her the money. If Jo follows it for a gift, Leo
gets his entire present back and the app shows everyone settled. Gift
intent comes from the family’s agreement. [Payment rule](../../../tabacus-rules-of-engagement.md#payment)

| How the family records who bears the cost | Result |
| --- | --- |
| Give Leo the full share on a named agreement used only for this ticket | Everyone settles with the one actual bank transfer. Maya remains the merchant payer. |
| Leo gives $20 and takes a third of the share | Jo owes Maya the remaining $40. |
| Give Leo the full share on terms also used for a separate $40 show | Leo is asked to pay another $40 for the other show, which Jo agreed to cover. |

A fixed **$20** gift also differs from a one-third share. When the $60 ticket
becomes $90, that share asks Leo for **another $10**. A second fresh model
expected only Jo to pay the remaining $70. Updating the proportions to 7:2
restores that result for the $90 ticket. The written rules also describe a
one-off exact-amount split requiring updated shares after a price change.
The replay uses the proportional split available in Casebook.

**One $60 gift across two people.** Maya pays $45 for Jo’s Saturday
class and $55 for Leo’s Sunday class. She promises to cover Saturday
first. Sunday’s receipt arrives first. Applying $55 there and $5 to
Saturday keeps Maya’s total gift at $60 but asks Jo for $40. A fresh
model expected Leo to owe that $40, with $45 of the gift on Saturday and
$15 on Sunday. If Jo has already paid, correcting the shares asks Leo to
pay **Jo** $40. If Jo attended both classes, correcting the receipt order
moves no money. If Saturday later costs $10 more, restoring the $60
limit makes Leo cover that whole increase even though Jo’s bill changed.
[Receipt order and price corrections](notes.md)

**Which part of the gift matters?** With Jo in a class before Leo and
one after him, both pupils can have $60 of fees and $30 already paid.
Moving $20 of Jo’s fees from Sunday to Friday makes Leo pay Jo $20.
Moving it the other way makes Jo pay Leo $20. Leo needs to check how
much of the gift was used before his class. [Three-class comparison](notes.md#what-leo-needs-to-check)

**Review question.** When someone pays for another member, would it help
to explain the difference between advancing the money and taking on the
cost? Changing who bears this ticket’s cost settles the gift. Applying that
change to a reused agreement can affect other tickets. [Thirteen replays](cases.py)
