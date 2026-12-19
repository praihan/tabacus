# The price of comparing approximate fractions

## 2026-12-17 · Research · Three calculation orders

For a price *x* in cents and *w* shirts out of *n*, we replaced exact
quotas with floats, still ranking fractions by size then ID. Both tied
remainders should be 12/28.

| Quota | Cy’s fraction | Flo’s fraction | Wrong replay |
| --- | ---: | ---: | --- |
| `x * w / n` | 0.4285714285715585 | 0.428571428570649 | Flo first |
| `x * (w / n)` | 0.42857142857110375 | 0.428571428572468 | Cy first |
| `x / n * w` | 0.4285714285715585 | 0.428571428570649 | Flo first |

All three passed the accepted stories. Each error produced the other
[replay’s](cases.py) six recipients. In `shirts.six` the 4:1:1 split
of $10 gives three remainders of 4/6. All three approximations put the
four-shirt buyer last and assigned Ana $6.66 instead of $6.67.

Comparing IDs as strings with exact arithmetic also passed the accepted
stories. It awarded the penny to Flo (11) ahead of Cy (5) in the control.

### Why six transfers force the recipients

Each buyer pays once. No buyer exactly covers a card, so each card
must receive two payments. With Flo first only Ana and Dev cover Gus
and only Cy and Eli cover Hal. With Cy first only Ana and Flo cover
Hal and only Dev and Eli cover Ivy. The remaining pair is forced.
All nine amounts differ by at least $9.99 within each plan.

## 2026-12-17 · Research · One photo changes the same penny

The hosting fee and card amounts match the shirts. Counts change as follows.

| Buyer | Original | Corrected | Both percentage labels | Pay before → after |
| --- | ---: | ---: | ---: | --- |
| Ana | 2,000 | 2,000 | 3.6% | Hal $10 → Gus $10 |
| Bo | 4,000 | 4,000 | 7.1% | Gus $20 → Ivy $20 |
| Cy | 6,001 | 6,000 | 10.7% | Gus $30.01 → Hal $30 |
| Dev | 8,000 | 8,000 | 14.3% | Ivy $40.01 → Gus $40.01 |
| Eli | 16,000 | 16,000 | 28.6% | Ivy $80.01 → Hal $80.01 |
| Flo | 20,000 | 20,001 | 35.7% | Hal $100.01 → Ivy $100.02 |

The remainders in units of 1/56,001 cent were 7,000, 14,000,
49,004, 28,000, 56,000 and 13,999. Only Cy and Flo changed,
to 21,000 and 42,003. Of the three cents left over, Eli and Dev
kept theirs and Cy’s went to Flo. No ID order affects the result.
The two six-payment plans are forced by the same sums as for shirts.

We ran the original viewer scripts in `spec/tabacus_tools/viewer/assets`
at `106e837` in Node with a document stand-in. The viewer showed
identical percentage labels totaling 100% and correctly flagged
Dev's switch from Ivy to Gus. Raw counts were in the snapshots. We did
not check browser layout.

Reusing old weights whenever all percentages rounded to the same tenth
(halves up) while retaining the edit history passed 40 accepted and
185 earlier research stories. Both photo stories rejected the old
shares at step 13.

### The cost of using an old instruction

The public API recorded all six transfers in buyer ID order, then
followed the remaining suggestions. Cy and Flo used current instructions.
Of 16 old/new assignments for the others only one avoided forwarding.
Two reached $120.02. Bo used the new and Dev and Eli the old recipients.
Ana could use either.

In `photos.saved` Ivy forwards $40.01 to Gus and $80.01 to Hal. With
two lists each repaying every advance exactly, no card can collect more
than double. Among three cards either only one has a surplus or only
one a shortfall. Forwarding is therefore bounded by the largest advance
when buyers pay exactly their debts using intact instructions.
