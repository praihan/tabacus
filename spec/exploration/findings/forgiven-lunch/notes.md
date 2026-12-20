# Which people have to pay across outings?

## 2026-12-20 · Research · The club’s six payments

Each set of people connected by payments must balance. Connecting
a set of *n* people needs at least *n* − 1 payments.

With nine open balances, six payments require at least three sets.
No debt equals a credit, so each set has to contain three people.
No three tournament members balance on their own. Two team debts
exceed any one volunteer’s credit and two credits exceed any one
team’s debt. Each triple must therefore contain a diner.

The $40 and $50 debts need another 50¢ each to match Ivy and Hal.
Flo’s $60 covers Gus and Ana. That gives three triples and meets
the bound. Without the diners the six tournament members need
five payments. Two separate sets would require two balanced triples.

In [the first replay](cases.py) Flo’s choice to pay Hal 50¢ instead
of paying Ana restores both lunch suggestions. The next suggestion
for Flo is already the other 50¢ to Ivy. This also shows why the
five-payment plan for just the teams could keep their three larger
transfers with a different tie-break.

## 2026-12-20 · Research · An order where every shortest plan changes recipients

Consider four diners and eight other members. In ID order they are
Ana, Bo, Cy, Dev, Eli, Flo, Gus, Hal, Ivy, Jo, Ken and Lee. Ana pays
$42 for lunch split equally among the first four. The others at lunch
send her either $10 or $10.50 each. A week later the last eight record
one $201 order. Four buyers take 40, 50, 50 and 61 units at a dollar
each. The four cards cover $40.50, $50.50, $50.50 and $59.50.

The public API and separate Casebook runs gave the following lists.

| Buyer | With $1.50 open at lunch | With lunch settled |
| --- | --- | --- |
| Eli | Ivy $40 | Jo $40 |
| Flo | Jo $50 | Ivy $40.50 and Lee $9.50 |
| Gus | Ken $50 | Lee $50 |
| Hal | Ana $1.50 and Lee $59.50 | Jo $10.50 and Ken $50.50 |

In the first column Bo, Cy and Dev also send 50¢ apiece to Ivy, Jo
and Ken respectively. Those are suggestions. No one has paid for
the order yet beyond the original card charges.

**With lunch settled**, the eight balances admit no pair or triple
that cancels. Six transfers require two sets of four. The only sums
shared by two debts and two credits are $100 and $101.

- Flo and Gus together owe $100. Ivy and Lee can collect it.
- Eli and Hal together owe $101. Jo and Ken can collect it.

**With lunch open**, no two balances cancel. Eight transfers among
twelve people require four triples. Every triple needs one diner.
Bo, Cy and Dev each supply the 50¢ difference between an order debt
and a card. Hal alone can cover Ana’s $1.50 together with a full card.

That forces Eli to Ivy, Flo and Gus to the two $50.50 cards, and Hal
to Lee and Ana. Nobody can keep any of their previous recipients.
This conclusion depends only on the amounts and the minimum payment
count. The larger case is documented here to keep the recurring
findings check small.

## 2026-12-20 · Research · How many open balances does it take?

Assume two disjoint outings, each balanced on its own. Only people
with open balances count here. The shortest plans split them into
as many balanced sets as possible. A balanced set of *n* people can
always settle in at most *n* − 1 payments by matching any debtor and
creditor for the smaller amount until everyone settles.

**One debt left over from lunch.** Take a shortest plan. At most two
sets contain diners. Replace those sets with the two diners together
and everyone else from those sets together. Both parts balance. If
the second part is empty, the diners were already on their own. This
preserves at least as many sets, so separation always works.

For one penny the repair is especially simple. Each diner has exactly
one transfer. If they pay across outings, have the buyer pay the
volunteer directly and restore the penny between diners. In
`climbing.cy_pays` Cy pays Eli, leaving only the original lunch penny
open after four payments for the equipment. When Ana pays Hal in
`climbing.ana_pays`, Bo’s single $22 payment becomes two payments of
$14.01 and $7.99. Bo still owes $22.

**Two debts to one diner.** Suppose every new balance exceeds the
whole waived amount in magnitude. At least one new buyer and volunteer
can keep each other in some pair of shortest plans, with and without
lunch.

- If separation is optimal, use the same plan for the new outing twice.
- Otherwise let *k* be the maximum number of balanced sets for the new
  outing alone. Together the outings need at least *k* + 2 sets to
  improve on separation. At most three sets contain diners. When
  *k* ≥ 2 this leaves at least *k* − 1 untouched sets, including at
  least one payment. Keep those sets and put the remaining new members
  together. That gives at least *k* sets without lunch and preserves
  those payments.
- When *k* = 1 every new buyer can start by paying any new volunteer
  the smaller of the two balances. Finishing greedily still attains
  the minimum. Some such pair must also pay each other with lunch
  open since the diners cannot cover a full new balance.

The three-waiver order above shows why this last guarantee stops
at two debts to one diner.
