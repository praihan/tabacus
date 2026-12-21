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

## 2026-12-20 · Research · Paying the difference after both edits

In `parking.member` Jo pays $225 at once. Change her first payment
to $200. The price correction now leaves Jo owing $100 and the usage
correction reduces that to $25. Paying that difference should leave
the friends as settled as in the first story.

I tried six mistakes, one at a time, on recording a payment. The
accepted collection of 40 passed all six. The new story detects
each at the final balances or the final plan.

| Mistake | Incorrect payment after Jo sends $25 |
| --- | --- |
| Use the original $400 charge for balances and suggestions, or for suggestions alone | Maya sends Jo $75 |
| Use the original halves for balances and suggestions, or for suggestions alone | Jo sends Maya $75 |
| Use only payments since the last change to a price or, separately, a split | Jo sends Maya $200 |

The earlier `jackets.match_total` in
[returning one jacket](../returning-one-jacket/cases.py) catches all six
too. The parking case uses an ordinary price correction and two
payments in the same direction. It needs no assumption about refunds.
