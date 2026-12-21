# When a matching agreement arrives later

## 2026-12-17 · Research · A later match

In isolation we attached existing one-off expenses to a new definition
when the start date, participants and weights matched the original bill.
We kept submitted history unchanged and ignored the default setting.
All 40 accepted and 110 earlier research stories passed.

Only [`flat.one_off_first`](cases.py) failed. Step 13 caught the
incorrect October shares. Maya would pay Jo $50. Under ordinary rules,
even recording the $450 payment before adding and correcting the October
terms leaves Jo owing $50. We checked that order through the public API.

## 2026-12-20 · Research · Matching weights when fixing a charge

I simulated looking up terms again on a price correction. If the
latest applicable definition had the same weights as the saved
one-off split, the revised expense used that named split. The
original history still showed a one-off charge. All 40 accepted
stories and 210 research stories from the start of this run passed.

In `flat.correct_the_charge`, both split choices initially gave
each friend a $500 share after the price correction. Only the later
Rent edit exposed the switch. Step 14 found $600 for Maya and $400
for Jo, leaving Maya owing Jo $50. The unchanged `flat.one_off_first`
story still passed with this error because nobody edited the price.
