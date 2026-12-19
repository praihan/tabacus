# Same people, different amounts

## 2026-12-17 · Research · Which plans win

In ID order Ana, Bo and Cy owe money to Dev, Eli, Flo and Gus. Only
Eli’s $100.02 and Gus’s $150 change, to $100.01 and $150.01.
Starting with four transfers we enumerated subsets of the twelve
possible pairs. A cycle can be shortened by alternating increases
and decreases, so we solved forests by clearing leaves, requiring
positive transfers and zero final balances.

* Before the edit four plans take five transfers. All have Bo
  paying Eli. In two, Ana pays Dev $99.99. Sending Flo the last
  cent comes before sending it to Gus.
* After the edit 50 plans take six transfers. Only one starts
  with Ana paying Dev a penny. No smaller first payment is possible.

We checked both lists against the public rules API in all 144
relative ID orders within the two sides. In 36, Ana had the same
two recipients before and after. Of these, 27 kept both amounts,
three shifted one cent and six swapped the penny and the $99.99.
These counts concern one purchase history.

### Mixing amounts

With the same two recipients each request can be at most $99.99.
Paying both maxima attains the $99.98 excess. We tried every combination
in both recording orders and followed the remaining suggestions.
Either complete list took six transfers totaling $550.02. Both pennies
took seven for the same total. Both large amounts took six totaling $650.

In Node with a document stand-in both comparison cards showed $100
and the explanation read “Ana owes $100, the same as before.”
Each account snapshot listed its correct amounts. This checked text
only.

## 2026-12-17 · Research · Paying the right total to the same people

Eli covers Ana’s $100.03 registration. Bo, Cy and Dev rent three, two
and four $100 kits. Eli, Flo and Gus cover $199.98, $200.01 and $400.01
of rent. Two edits change only who supplied the $100 cash deposit.
All six pairs stay fixed in the three [lists](cases.py).

| Deposit credited to | Ana → Eli | Ana → Flo | Ana → Gus | Bo → Eli | Cy → Flo | Dev → Gus |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bo | $100.01 | 1¢ | 1¢ | $200 | $200 | $400 |
| Cy | 1¢ | $100.01 | 1¢ | $300 | $100 | $400 |
| Dev | 1¢ | 1¢ | $100.01 | $300 | $200 | $300 |

Bo, Cy and Dev followed the last list. For each choice by Ana we
recorded the six transfers in all 720 orders through the public API,
then settled. The results held in every order.

| Ana’s row | Extra payment | Count | Total moved |
| --- | --- | ---: | ---: |
| First | Eli pays Gus $100 | 7 | $1,000.03 |
| Middle | Flo pays Gus $100 | 7 | $1,000.03 |
| Last | None | 6 | $900.03 |

If instead Ana sends all three large amounts, she has paid $300.03
on a debt of $100.03. The final replay shows Bo paying her $200.
All seven transfers together move $1,100.03.

Only four of 144 relative ID orders within the two sides gave both
the three large amounts in turn and the same six pairs throughout.
Twelve gave the three large amounts in turn. We tried all orders of
the four buyers and all orders of the three cardholders.

### What unchanged names guarantee

A shortest plan is a forest. Cutting any edge makes its amount the
net balance of one side of the cut. If the whole plan keeps the same
pairs, moving a deposit between buyers changes each payment by the
deposit amount or leaves it alone. For the penny edit in the first
example, the $99.98 shift therefore requires someone else’s partners
to change. For the $100 edit above the shift is possible even with
all partners fixed.

Three fixed card balances and three varying payments from Ana require
at least seven unsettled people if all pairs stay fixed. Each card
needs at least two senders for Ana’s part to vary. Six transfers in
a forest need at least seven people.

### More than three requests

For *k* recipients on every list, each request can be at most Ana’s
debt less *k* − 1 pennies. The three-request replay reaches that bound
on every request. Here is a family that reaches it for larger groups.

Give Ana the lowest buyer ID and a debt of $100 plus *k* pennies.
Take *k* other buyers with 2, 4, 8, …, 2^*k* kits respectively at
$100 each. Give each a corresponding cardholder due the cost of
those kits plus 1¢. Credit one of those buyers with a $100 deposit.
Assume *k* is less than 10,000, so the pennies sum to less than $100.

Only Ana supplies pennies above whole hundreds, all *k* of them.
Each card needs one. No proper subset balances, so a shortest plan
connects everyone in 2*k* payments. Each other buyer can pay their
corresponding card and Ana make up the differences.

Remove Ana from any shortest tree. Each branch gets one payment
from her, equal to a penny per card plus zero or one hundred dollars.
The excess in hundreds equals the cards’ kit count minus their buyers’
kit count plus one if the deposit belongs to the branch. Kit counts
are even, so they must match. Distinct powers of two identify exactly
which buyers match the cards.

The earliest card by ID comes first for Ana. Its smallest possible
payment uses just its matching buyer in that branch, since each extra
card adds a penny. Repeat for each card. Moving the deposit therefore
moves the $100.01 payment. The public API confirmed all positions
for *k* = 2, 3 and 4. The family assumes no payments between edits.
