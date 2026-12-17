# Research notes for `correction-order-changes-transfers`

## 2026-12-16 · Research · What waiting minimizes

Assume the same corrections eventually take effect and the group settles
in full. Waiting lets the group settle the final balances directly.
The sum of the final debts is the least cash that must move. Paying
creditors directly reaches that minimum.

To compare counts, connect everyone who exchanged money along the way.
Each connected group settles its own final balances. Connecting a group
of n people took at least n − 1 payments. The same group can settle
directly in at most n − 1 payments because each transfer can clear at
least one balance. So the shortest plan after both edits can match or
beat the total count of any route that pays between edits.

An individual can still prefer the other route. In the [solo rehearsal
cases](cases.py), Jo pays Maya $120 early and Leo later pays Jo $60.
Waiting also takes two transfers and moves just $120. Maya now has two
deposits to reconcile instead of one.
