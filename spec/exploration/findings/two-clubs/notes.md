# How many transfers and entries are necessary?

## 2026-12-20 · Research · Two clubs with the same six people

Each bank transfer has one sender and one recipient. The friends
record a payment in each Circle to which the transfer applies.
They count each cent once, in its actual direction. In `clubs.five`
the portions are as follows.

| Bank transfer | Swimming | Running |
| --- | ---: | ---: |
| Ana to Dev $50 | $20 | $30 |
| Bo to Eli $50 | $30 | $20 |
| Cy to Flo $60 | $40 | $20 |
| Ana to Eli $10 | — | $10 |
| Cy to Eli $10 | — | $10 |

### Why five transfers are necessary

Draw a line for each bank transfer. Connecting all six people needs
at least five lines. If there are fewer, some set of at most three
people settles on its own. Its members would have to balance in
**both** Circles, since nobody outside that set pays them or
receives money from them.

* Everyone starts with a balance in both Circles.
* No pair balances in both. The matches are different on the two lists.
* No three balance even in one Circle. The two smallest amounts on
  either side add up to $50, more than the largest on the other side.

This also rules out four transfers with a friend passing money on.

### Why five transfers need at least eight entries

Each Circle needs at least three payments. In a three-payment finish
the amounts must pair up exactly. The two clubs’ three-payment lists
have no pair in common.

Could one club record three payments and the other four? The four
lines would again leave a set of at most three people settling on
its own. That must be one matching pair. The other club’s list pairs
each of those two people with someone else. That leaves at most one
of its three payments that can share a bank transfer with the other
club. Seven entries with at most one shared transfer still need at
least six transfers.

For a separate check we tried every choice of debtor and creditor
in each Circle, recording the smaller balance through the public
rules API until everyone settled. Each Circle allowed 13 distinct
sets of sender and recipient pairs. Of the 169 combinations, nine
used just five different pairs across both clubs. All nine took
eight entries.

### Why adding balances leaves $40 to move

In `clubs.three` the buyers apply each transfer according to what
they owe in each club. In Swimming, Dev and Eli each receive $10 too
much and Flo receives $20 too little. Running has the opposite gaps.
Following both remaining lists moves $20 each way.

Changing the applied amounts cannot eliminate that extra $40.
Consider Ana and Flo together. Ana owes $20 for caps and Flo
advanced $40. However they divide Ana’s $60 transfer, the pair
still needs $20 from outside in Swimming. For vests Ana owes $40
and Flo advanced $20, so the pair must send $20 out in Running.
Neither of the other two bank transfers touches either of them.
