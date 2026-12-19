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
