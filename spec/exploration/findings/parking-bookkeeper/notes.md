# Who can correct parking and which terms apply?

## 2026-12-17 · Research · Editor and order

In separate tests, require a contributor or participant to enter or
reprice a bill, or a participant to create or correct a split. All 40
accepted stories passed. Of 146 earlier research stories, four print
stories caught the split creation restriction. None caught the others.

| Restricted operation | First failure in `parking.member_enters` |
| --- | ---: |
| Create split | 1 |
| Enter bill | 2 |
| Reprice | 13 |
| Correct split | 19 |

When Maya made the original entries, only the corrections failed at
the same steps. Both outsider controls passed.

The public API tried all assignments of three members to five actions
in both correction orders. Across 486 histories, an outsider tried each
action first at the same instant. All 2,430 outsider attempts failed
and all 2,430 member attempts succeeded. Each order ended settled with
one $225 transfer.

## 2026-12-17 · Research · Which split survives a price edit?

All five successful price corrections in the 40 accepted stories
are on one-off bills. We tried two mistakes in separate Python
processes. Both passed every accepted story.

* Convert the named split to one-off weights when the charge changes.
  The price-first replays fail at step 20. The new agreement no
  longer reaches the bill, leaving Jo owing $75. In the opposite
  order the amounts still work, but step 19 catches the lost link.
* Keep the named split. When recalculating a charge correction, look
  up its definition in the ledger as it stood at original entry.
  All 159 earlier research replays pass, including the price-first
  ones. With the agreement fixed first, step 20 now finds the old
  halves instead of the new shares, leaving Jo owing $75.
