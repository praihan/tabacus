+++
status = "open"
areas = ["splits", "payments", "settlement"]
+++

# Correcting Sunday first makes Jo reimburse Maya twice

Maya books the same $60 rehearsal room on Saturday and Sunday. Both
bookings initially use her solo agreement. The confirmations show Maya
and Jo shared Saturday, and Jo and Leo shared Sunday. Maya paid the
studio both times. Jo owes her $60 across the weekend and Leo owes $30.

| When the band pays | What members send Maya | Transfers |
| --- | --- | ---: |
| After each edit, Sunday corrected first | Jo $30 and Leo $30, then Jo $30 | 3 |
| After each edit, Saturday corrected first | Jo $60, then Leo $30 | 2 |
| Once both corrections are in | Jo $60 and Leo $30 | 2 |

**Member expectation.** A fresh model expected Jo and Leo each to pay
Maya once, after checking and correcting both receipts. It expected Maya
to remain the payer of both $60 charges.

**Observed behavior.** A dated agreement applies until the next definition.
Saving Sunday first changes each receipt only once. That lets Jo settle
Sunday before her Saturday share appears. Saving Saturday first temporarily
lists Maya and Jo on Sunday too, which lets Jo pay her two shares together.
The band moves $90 in all three replays. Payments between saves are a choice
the members make. [Dated split rules](../../../tabacus-rules-of-engagement.md#named-split-definition)
and [Casebook replays](cases.py)

**Who collects the money?** Suppose Jo uses Saturday alone and Leo uses
Sunday alone. A second fresh model expected each to send Maya $60 after
both corrections. The replay confirms it. Paying after Saturday’s edit
lets Maya receive just one transfer, but Jo fronts the whole $120 and
must collect $60 from Leo. Both routes take two transfers. The group
moves $180 when Jo fronts both sessions, or $120 when everyone waits.
[Save-order comparison](../../experiments/save_sequences.py) with `3 2 --cap 2`
for the two weighted dates or `4 3` for three equal-share bookings.

**For review.** In [023](../023-temporary-meals/finding.md), latest-first
saved the household $120 in bank movements. Here the band minimizes both
the amount and the number of reimbursements by paying after the last
correction. Consider explaining when a set of related corrections is
ready to settle.
