# Research leads

Check [active evidence](findings/), the [written rules](../tabacus-rules-of-engagement.md)
and [accepted scenarios](../scenarios/) before starting. Keep this page
short. Replace exhausted leads with the next useful experiment.

- **Member surprise.** Jo sends $20 for an $18 share and says “keep the change.”
  Correct the bill after recording $18 versus $20.
  Compare [the grocery advance](findings/early-grocery-refund/finding.md)
  and [a gift for Jo](findings/gift-recipient-owes-for-ticket/finding.md).
- **Rule check.** Compare the written sole-payer rule to the public API and
  Casebook when the payer list includes a zero. Change the total twice.
  [The zero contributor example](findings/zero-contributor/finding.md)
  already covers the first change.
- **Casebook gap.** Try a correction that leaves the bill under discussion
  unchanged while materially changing an earlier bill. Look for an accepted
  assertion on the earlier allocation and the next definition’s boundary.

## When to reopen a search

- [The full payment search](findings/full-payment-settles-neither-member/notes.md)
  found no changed unpaid instructions in 1,820 full payments
  (`full_payment_grid grid 5 3`). Recheck after planner changes, or isolate
  an intervening entry.
- The [settlement rule](../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)
  breaks ties by ID and amount.
  [The scheduled payment example](findings/scheduled-payment/finding.md)
  adds an external commitment. Bring a different consequence before
  revisiting it.
- Payment deletion, moving payments between Circles and direct one-off
  roster edits need support in [rules](../tabacus_rules/groups.py) and
  [Casebook](../casebook/declaration/vocabulary.py). Until then, label
  replacement sequences as workarounds.
