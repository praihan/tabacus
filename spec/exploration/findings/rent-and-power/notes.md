# Testing whether named splits stay independent

## 2026-12-17 · Research · Two independent mistakes

Of 43 final Circle snapshots in 40 accepted stories, 26 had no named
split and 17 had one. All 40 stories passed each isolated change.

- Choose the latest eligible definition by date alone, keeping the
  requested split name. Ties went to the first entry. Both replays
  stopped at scenario step 2. The electricity bill used Rent’s
  definition ID even though the shares were still correct.
- Apply the corrected weights to all definitions effective that day,
  preserving the single submitted edit in history. The rent replay
  caught the changed power shares at step 16 and the power replay
  caught the changed rent shares at step 15. In both snapshots the
  suggestion was Maya paying Jo $150.

## 2026-12-20 · Research · When the only available agreement is for rent

I tried using the latest eligible definition of any split when the
chosen split had none. All 40 accepted and 210 earlier research
stories passed. Step 3 of `home.power_needs_its_own_terms` caught
the September bill being accepted. The rules API with that change
gave Jo half of $200 under Rent.

Taking the last eligible definition entered also passed the accepted
stories. It assigned September’s terms to the October 31 bill, leaving
Jo owing $50 for that bill. Step 14 caught the wrong definition.
The unmodified model uses October’s terms and charges Jo $150.
