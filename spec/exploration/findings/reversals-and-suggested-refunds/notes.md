# Research notes for `reversals-and-suggested-refunds`

2026-12-13

## When a return follows a different route

The [return search](../../experiments/return_routes.py) fully reimbursed a
receipt before zeroing it. Every observed return matched the original
transfer count. With three buyers and three merchant payers, the first
different pairing occurred at $80 in 6 of 441 ordered allocations using
positive $10 steps. Through $240, 3,146 of 320,804 allocations differed.
Two buyers and four payers gave no differences through $180. These tests
assume a duplicate entry and actual reimbursements.
