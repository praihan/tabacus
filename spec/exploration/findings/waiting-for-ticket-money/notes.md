# When unrelated purchases can save a payment

## 2026-12-17 · Research · Why six people are needed

Among 40 accepted stories the largest Circle had two people in 27,
three in eight and four in five. Below six unsettled members at least
one of two disjoint balanced sets is empty or an exact pair.

Such a pair can settle directly in some shortest plan. Suppose instead
the debtor pays *k* other people and the creditor collects from *m*
other people. Those outgoing and incoming totals are equal, even if
the pair also pays each other. Route the *m* senders to the *k*
recipients instead. Clearing one balance at a time takes at most
*k* + *m* − 1 payments because the last clears two. Adding the direct
payment between the pair costs no more than the original route.

The [six-person case](cases.py) saves one transfer over settling
the two purchases separately.

## 2026-12-17 · Research · No matching amounts

The [nine-person replay](cases.py) has costume buyers owing $40 and
$100 to four cardholders due $10, $20, $50 and $60. No subset of the
cards totals $40. The buyers need five transfers to settle that bill
alone. Bo and Flo owe $30 and $110 on the tickets, requiring two more.

Combining the bills saves a transfer. To see why the new pairings are
forced, connect people who pay each other. Each connected set has
equal total debts and credits. Joining *k* people requires at least
*k* − 1 transfers. With no matching debt and credit, each set has at
least three people. Six transfers for nine people therefore require
exactly three sets of three.

Eli, due $140 for tickets, needs two buyers. Taking the ticket buyers
leaves the costume amounts unable to form two balanced triples. The
only other choice is the $40 and $100 costume buyers. Bo’s $30 must
then go to the $10 and $20 cards, leaving Flo to cover the $50 and
$60 cards.

Nine people are necessary for such a saving without a matching pair.
Two separately balanced sets can always settle in at most the number
of unsettled members minus two payments. Beating that requires at
least three connected sets, each of at least three people here.
