# Research notes for `reversals-and-suggested-refunds`

2026-12-13

## When a return follows a different route

After everyone follows the original plan, zeroing the duplicate reverses
each starting balance. Reversing every transfer therefore works. A
shorter return plan would also give a shorter original plan by reversing
it, so the minimum count stays the same. The ID tie-break can pick new
pairs because senders and recipients now trade places.

The search compared exact reversals with the new suggestions for every
ordered allocation of shares and advances in positive multiples of $10,
with buyer IDs first. For three buyers and three merchant payers, the first
difference occurred at $80 in 6 of 441 allocations. Through $240, 3,146 of 320,804
differed. Two buyers and four payers gave no differences through $180.
These checks assume an erroneous entry, actual reimbursements and no
other balances.
