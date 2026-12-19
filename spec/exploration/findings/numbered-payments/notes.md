# Payment IDs and row order

## 2026-12-17 · Research · The row after the extra $100

We ran the original viewer scripts in `spec/tabacus_tools/viewer/assets`
at `106e837` in Node with a minimal document stand-in. For both
[replays](cases.py) we compared Jo's `payments` rows at focus with the timeline.

| Source | First transfer | Second | Third |
| --- | --- | --- | --- |
| History in both stories | Jo sends $500 | Jo sends $100 | Maya returns $100 |
| Payments with 3, 2, 1 | Maya returns $100 | Jo sends $100 | Jo sends $500 |
| Payments with p3, p2, p1 | Jo sends $500 | Jo sends $100 | Maya returns $100 |

The list renderer in `views.js` iterated over the payment object.
We also took the same three payment
records and varied just the keys in Node. All six permutations of
“1”, “2” and “3” came out in numeric order. “03”, “02” and “01”
kept their insertion order.

### If the checks use the same order

An isolated Python lookup sorted array indices first, leaving other
keys in entry order. All 40 accepted stories, 135 earlier research
stories and the lettered control passed. The count after “2” was one
either way. Step 14 caught $0 from Maya where $100 was expected.
