# When can a group finish every receipt with the money already available?

For the [four outing receipts](../findings/030-cardholder-order/finding.md),
the answer depends on **who holds the money after the next transfer**.
Paying Cy first lets everyone reimburse each receipt once. Paying Bo first
leaves Ana, Cy and Dev with $10 between them and $70 in receipt-matched
payments left to make. Each can be at most $10, so seven more are needed.

This calculation assumes each incoming payment can be spent immediately,
the bank charges no fees, and nobody can supply funds beyond the opening
amounts. Money may move only in the direction of an unpaid receipt, up
to the amount it still needs. These are explicit choices by the friends.
Tabacus itself clears the outing with two suggested payments in any order.

## A test when installments are allowed

Draw one arrow per remaining receipt, from the person who owes it to its
cardholder. Each arrow has a positive balance in cents. Check two things.

1. Each person’s available cash plus the reimbursements they will receive
   must cover the reimbursements they still have to send.
2. For each connected set of remaining arrows, at least one member of
   that set must already have a cent available. When identifying sets,
   an arrow connects its endpoints regardless of which one will pay.

Together these conditions are necessary and sufficient. The first checks
whether anyone would finish with negative cash. The second rules out a
set in which everybody is waiting for someone else to pay first. Cash
held only by people outside such a set cannot pay its first cent.

To see why they suffice, replace every unpaid cent with an arrow. Add one
temporary accounting vertex. Give it an arrow to each member for every
cent of that member’s opening cash and an arrow from each member for every
cent they should hold at the end. Every vertex now has the same number
of incoming and outgoing arrows. In each funded set these arrows admit a
closed walk using every arrow exactly once. Follow unused arrows until
returning to the start, and splice in another closed walk at any visited
vertex with unused arrows until they are all covered.

Each departure from the accounting vertex starts a walk with a cent from
that member’s original cash. Each return leaves the cent with its final
holder. The intervening arrows are actual receipt payments made in a
funded order. Combine adjacent cents when possible. This establishes
feasibility, without promising a convenient number of bank transfers.

For the outing, let the meal and Cy’s admission each cost `r`, and let
`c` remain available after the bus has been reimbursed. Ana still needs
to send Cy `r + c`. If `c > 0`, the three receipts take exactly
`3 × ceil(r / c) + 1` further transfers. Circulate up to `c` around the
three friends until the two `r` receipts have been paid, then send the
last `c` to Cy. At `c = 0`, none of the receipts can be paid from that
set’s available money.

## Checks

Run `python -m exploration.experiments.receipt_liquidity 3 2` and then
`4 1` from `spec/`. The search tries every affordable one-unit transfer
at every reachable snapshot and checks the criterion separately. All
8,174 three-person and 64,978 four-person snapshots agreed. In 444 of
the four-person snapshots, someone had cash but an outstanding set of
receipts still could not finish.

For transfer counts run `python -m exploration.experiments.receipt_cash 24`.
All 600 pairs of receipt amounts and available cash matched the exact
count or the zero-cash boundary. [Feasibility search](receipt_liquidity.py) ·
[Transfer-count search](receipt_cash.py)
