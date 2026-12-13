# Nine is the smallest group where one extra transfer can meet both sides’ limits

Among shortest plans, first minimize how many times the busiest diner
must send. Independently minimize how many deposits the busiest shopper
must match. The [nine-person picnic](../findings/019-market-receipts/finding.md)
can meet both limits in eight transfers, although seven suffice to settle
the group. No group of eight or fewer can have this particular trade-off.

This applies to direct payments between people with positive debts and
positive claims. It concerns the two best workloads on shortest plans.
A group of seven can already use an extra transfer to improve one side’s
workload *beyond* its best on any shortest plan.
[Three $30 boxes](picnic-scaling.md#when-only-the-diners-care)

## Which group sizes need checking?

A shortest plan is a forest. A cycle would allow an amount to be shifted
around it until one transfer vanished. Every component of the forest
balances on its own. Each component is also irreducible, meaning that
no proper subset of its people balances. Splitting such a subset off
would reduce the number of transfers.

If the shortest plan is connected, no extra payment can rescue conflicting
workload limits. Remove cycles from any plan that meets them. The resulting
forest already uses at most the original number of transfers and keeps the
limits. With at most three people on either side, a disconnected shortest
plan can always meet both individual limits.
[Three-diner argument](picnic-scaling.md#why-an-extra-transfer-cannot-help-three-diners)

That leaves **four diners and four shoppers**. In any disconnected shortest
plan no component has more than three diners or three shoppers. A maximum
of three on either side is therefore automatically respected. A maximum
of one on either side means the group settles in four payments, with
one per person on both sides. The only possible conflict is between a
maximum of two sends and a maximum of two receipts.

## A test for a small component

In an irreducible component with three diners and either two or three
shoppers, everyone can stay at two transfers if and only if each amount
fits within the two largest amounts on the opposite side. Necessity follows
because each person can deal with at most two counterparties.

- **Two shoppers.** Write their claims as `u ≤ v` and the debts as
  `a ≤ b ≤ c`. Because `v` fits within `b + c`, we have `a < u`.
  Also `b < v`, since otherwise `b + c` alone would reach the entire bill.
  Apply `a` to `u` and `b` to `v`. Split `c` between the two remainders.
- **Three shoppers.** Write their claims as `u ≤ v ≤ w`. Exchange the
  roles of diners and shoppers if needed so `c > w`. An equal amount
  on each side would contradict irreducibility. Lay the debts end to end
  on a line, then lay the claims along the same line. A diner pays for
  the part of their interval that overlaps each shopper’s interval.
  If `a < u`, order the debts `a,b,c` and the claims `u,w,v`. Their
  interior boundaries alternate because `a < u < a+b < u+w`. Here
  `c < v+w` and `c > v`. If `a > u`, order the debts `b,c,a` and the
  claims `w,v,u`. The boundaries alternate as `b < w < b+c < w+v`.
  The first inequality follows from equal totals with `a > u` and
  `c > w`, the second from the two-debt limit for `w`, and the third
  from `a > u`. Alternating boundaries let each interval overlap at
  most two on the opposite side.

Equality between a proper sum of debts and a proper sum of claims would
split the component, which is why the inequalities above are strict.

## Why four against four cannot require an extra payment

Assume each side can separately reach its two-transfer limit in a shortest
plan, but neither plan can reach both. A shortest plan with at most two
sends must have a shopper receiving from three diners in one component.
The fourth diner, **A**, is alone on the sending side of the other
component and reimburses at most two shoppers. In the larger component
there are three diners and two or three shoppers. Its diners’ amounts
already fit within two claims. By the small-component test, some shopper
**Y** there must be owed more than **any two diners outside A** can pay
together. Otherwise that same partition could meet both limits.

Read a shortest plan with at most two receipts the other way around.
Some shopper **B** is alone on the receiving side of one component and is
funded by at most two diners. In the other component, some diner **X**
owes more than **any two shoppers outside B** can receive together.

If X differs from A and Y differs from B, Y’s amount exceeds X’s and X’s
exceeds Y’s. Thus Y is B or X is A. By symmetry, take Y to be B.

B must be funded by A and at most one other diner, since no two diners
outside A can cover B. X is outside that set. If a second diner, T,
helps A fund B, then B exceeds the sum of X and T. Subtract T’s amount
from both sides and A’s amount exceeds X’s. If A funds B alone this
inequality already follows from B’s size. Yet A is exactly covered by
at most two shoppers outside B in the first plan, and X exceeds their
combined amount. This contradiction rules out the last group of eight.

Run `python -m exploration.experiments.small_markets 31` from `spec/`
to compare the small-component criteria with an independent path search
and to check all four-against-four margins through 31 units.
Of 257,966 four-against-four allocations, 251,780 had a disconnected
shortest plan and every one met both individual limits at once. All 212
conflicts occurred in connected shortest plans. The component check
also covered 7,640 irreducible three-by-two and 19,686 irreducible
three-by-three allocations.
[Finite check](small_markets.py) · [Path search](capped_paths.py)
