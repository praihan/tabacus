# How far a price correction can change shares and payments

## 2026-12-17 · Research · Which weights survive a correction?

Reusing the last positive shares in cents as weights on a corrected
one-off bill passed all 40 accepted stories. The [accepted $20 bill](../../../scenarios/expenses/test_charge_corrections.py)
uses $5 and $15, preserving its 1:3 ratio. The simulated change uses
3,001:3,001:1,001 for groceries instead of 3:3:1. At $70.04 Maya
gets $30.02, Jo $30.01 and Leo $10.01. The ledger misses the penny
from Jo to Leo. The $70.05 control passes.

## 2026-12-17 · Research · How many balances can a penny reopen?

In the [delivery replays](cases.py) Mia and Jo each took one bag,
the other three took three each. At $110.06 both single bags lose
1¢ and all three large orders gain 1¢. Mia also paid the extra cent.
At $110.04 only Mia owes Jo a penny. An independent agent initially
expected Mia to absorb the difference, then predicted all three
payments if rerounded. It was unsure who won the tie at $110.04.
Mia has the lower ID.

### Starting settled with a sole payer

Keep weights and payments fixed. No share can lose more than 1¢ since
its whole-cent part cannot fall. Gaining 2¢ would require crossing a
whole cent and winning a previously missed remainder. If *r* people
cross and there were *s* leftover cents, *s* + 1 − *r* now remain.
At most *r* − 1 prior winners crossed if a loser crossed. The remaining
winners still outrank that loser and fill the available places.

One more person gains 1¢ of cost than loses 1¢. Only nonpayers whose
shares rise need to send money, so at most ⌈*n*/2⌉ payments suffice.

Let *k* people including the payer take one bag each, and *k* + 1
people take three each. There are 4*k* + 3 bags. Start at $10 per bag
plus one cent per person. In units of 1/(4*k* + 3) of a cent, the
remainders are 2*k* + 1 for singles and 2*k* for triples. Singles get
all *k* leftover cents. After the increase the remainders are 2*k* + 2
and 2*k* + 3. Triples take all *k* + 1 cents. Every balance reopens.

We checked the construction with the public rules API at 3, 5, 7, 9
and 11 people. Each time we recorded every opening suggestion, verified
settlement and increased only the charge by one cent. The new lists had
2, 3, 4, 5 and 6 payments respectively.

## 2026-12-17 · Research · Starting with every balance open

In the four-card delivery the opening plan pairs four matching amounts.
If Mia pays the extra penny, debts become $10 and three lots of $30.02,
credits $10.03 and three lots of $30.01. No nonempty subset of debts
matches one, two or three $30.01 credits. A proper balanced subset
including Mia would have a balanced complement. All eight members must
connect, requiring seven payments. Flo’s $30.02 instead matches one
buyer, leaving six people to connect.

### A bound for larger Circles

Increase a charge and one card contribution by 1¢. Hold everything
else fixed. With *n* initially nonzero balances the minimum grows by
at most ⌊(*n* + 1) / 3⌋ payments. Eight people can need three more.

Each connected set of the old plan has at least two people. Group sets
with nonzero net changes into minimal batches summing to zero. A batch
of *t* sets needs at most *t* − 1 extra payments. Each set needed at
least its size minus one to connect it. The batch needs at most its size
minus one by clearing a balance each time and two on the last payment.

A change of *x* cents needs at least max(2, |*x*|) people by the share
bound, allowing one fewer where the card changed. We show each batch
requires 3(*t* − 1) people before that single allowance.

### Counting people in a batch

Let *a* be the largest gain and *b* the largest loss in magnitude.
Start with any change, then keep picking a change of the opposite
sign to the running sum. The *t* − 1 sums before the end are distinct
and nonzero, or there would be a smaller part summing to zero. Except
for the initial sum they lie strictly between −*b* and *a*. Thus
*t* ≤ *a* + *b*. Starting with a change strictly inside the interval
gives *t* ≤ *a* + *b* − 1.

The two extreme sets and at least two people per other set give at
least *a* + *b* + 2(*t* − 2) people. We need one more only if
*t* = *a* + *b*. In that case every gain equals *a* and every loss
has magnitude *b*. If either is one, the two-person minimum supplies
the extra person. Otherwise, two sets already suffice for *t* = 2.
For *t* > 2 the larger magnitude is at least three. If it occurs
twice, its second set supplies the extra person. If it occurs just
once it is at least 2(*t* − 1), the sum of all opposite changes,
which is already enough alongside the other sets.

### Reaching the bound for arbitrarily large groups

For any *k* ≥ 3, let *k* − 1 people take one bag each and *k* people
take *r* bags each, with *r* odd and at least *k*. Mia covers all
the singles, including her own. Each of *k* other people covers one
large order. This gives 3*k* − 1 people.

With *W* bags in total, start at *D* cents per bag plus (*W* − 1) / 2
cents for the order. Take *D* greater than *k*(*r* + 1). A single
costs *D* + 1, a large order costs *rD* + (*r* − 1) / 2. A one-cent
increase on Mia’s card switches the leftover cents from singles to
large orders. The fractions change from (*W* − 1) / (2*W*) and
(*W* − *r*) / (2*W*) to (*W* + 1) / (2*W*) and (*W* + *r*) / (2*W*).

Initially 2*k* − 2 transfers suffice, one per debtor. After the edit
a balanced set excluding Mia with *s* single buyers, *u* large buyers
and *v* other cards would require

```text
D × (s + r × (u − v)) = (v × (r − 1) − u × (r + 1)) / 2.
```

The right side has magnitude below *D*, so both sides must vanish.
Since *s* < *r*, this requires *s* = 0 and *u* = *v*, then *u* = 0.
Everyone must connect. The minimum becomes 3*k* − 2, an increase of
*k*. Direct rules API checks at *D* = 1,000 gave four then seven
transfers for (*k*, *r*) = (3, 3) and six then ten for (4, 5).

## 2026-12-17 · Research · From $10.01 to $40

Mia stores one photo. Four other people store 1,250 each.
At $10.01 her remainder is 1,001/5,001 of a cent. The others
each have 1,000/5,001. Mia gets the only leftover cent.
At $40 hers is 4,000/5,001 and each other person has
4,001/5,001. All four beat her. The last price at which she
can pay nothing is $40.

### How far can the price rise?

With *n* participants, a winner of a leftover cent must have
a remainder of at least 1/*n*. If there are *a* cents to distribute,
the other *a* − 1 winners account for at most *a* − 1 of them.
The rest, totaling at least one, have remainders no larger than
the last winner’s. Likewise a loser has a remainder of at most
(*n* − 1)/*n*, by the same argument with one minus each remainder.

If a share falls, it must lose its leftover cent and keep the
same whole-cent part *f*. So the price multiplier is strictly below

`(n × f + n − 1) / (n × f + 1)`.

Equality would require everyone to tie both times and the same
person to come first by ID and then last. In particular, if the
price at least doubles, the only possible drop is from 1¢ to zero.
With five people even that requires less than a fourfold increase.

The bound can be approached for any *n* ≥ 3. Let one person have
one photo and the others each have *n* × *t*, for a positive integer
*t*. Write *W* for the total and *m* for *n* − 1. Increase the fee
in cents from *fW* + *mt* + 1 to *fW* + *m²t*. On the first bill
the single photo beats every other remainder by 1/*W* of a cent.
On the second it loses by 1/*W*. Increasing *t* brings the ratio
arbitrarily close to the bound.

We checked these two prices and their immediate outer neighbors
through the public rules API with *n* from 3 through 20, *t* in
1, 2, 3, 5, 10, 100, 250, 10,000 and *f* in 0, 1, 2, 9, 99, 1,000,
9,999. In all 1,008 combinations the single photo's shares in order
were *f*, *f* + 1, *f*, *f* + 1 cents.

### Why exact multiples are different

Multiply a price by an integer *d* ≥ 2. Only a one-cent winner
could pay less. Their old remainder would have to stay below a
whole cent even after multiplication. Nobody who previously missed
a cent can pass them, since those remainders also just multiply by
*d*. Only the other *a* − 1 winners can turn fractions into whole
cents, at most *d* − 1 each. This leaves at least
*d* × *a* − (*a* − 1)(*d* − 1) cents, enough to keep the winner.

Every noninteger rational multiplier above one can produce a loss
for **some** group and price. Take *n* large enough that the
multiplier times *n* is an integer, and that the fractional part
of the multiplier plus the multiplier divided by *n* is below one.
Start with *n* cents. Give the earliest member weight 1 and each
other person weight *n* + 1. The first person wins the tie and
everyone pays 1¢. After multiplication, every other remainder
exceeds the first by the fractional part of the multiplier. The
first member pays nothing.

For every reduced fraction *p/q* with 2 ≤ *q* < *p* ≤ 100 we used
the smallest multiple of *q* meeting those conditions. The public
rules API confirmed the loss for all 2,944 fractions. The examples
use 3 to 100 participants and do not imply that a given receipt
or group can exhibit it.
