# Review notes for 002

## 2026-12-12 · Open question

Requested 2026-12-13 01:09:15 UTC.

> I don't want to overcomplicate our tie-breaker rules. How can we keep stability easily?

Compare the simplest alternative against the current rule. Distinguish preserving
a pairing when plans tie from adding an extra transfer to preserve it.

## 2026-12-12 · Following the earlier instruction

Casebook replayed Ana sending Dev the original $10 after Bo's $10 payment to
Cy. The only remaining suggestion was Bo paying Cy $10. His payment settled
everyone. Keeping the original recipients would cost two payments from the
tie, the same as switching. In the cabin correction (001) it would cost three
instead of two.

A proposal for discussion is to subtract a recorded payment from the previous
suggestion it follows. Keep the remainder of that plan if it still qualifies
as a shortest valid plan. Otherwise use the existing rule. This needs the
plan from immediately before the payment, so identical balances reached by
different histories could show different recipients. Would that be acceptable
to keep Ana's instruction steady?

## 2026-12-12 · Cost of the proposed rule

The owner asked how much complexity this adds. The current planner takes
only balances. A narrow version would use the group's plan immediately before
accepting a new payment, which the app would have to retain or reproduce in
acceptance order. If the sender, recipient and amount match part or all of a
suggestion, test the whole unpaid plan for validity and minimum payment count.
Use the ordinary balance calculation for corrections, overpayments and other
changes. This proposal avoids ranking partly preserved plans. Its tradeoff
is that the same balances can lead to different recipients. No choice yet.

## 2026-12-12 · Owner decision

Asked whether keeping Ana's recipient steady justified giving different
suggestions for identical balances, the owner said, “No that doesn't seem
worth it.” This settles the partial-payment tie question. [Decision D001](../../decisions/D001-partial-payment-ties.md)
