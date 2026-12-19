# Checking the recipient beyond the name

## 2026-12-17 · Research · Same name, same avatar

We checked the original scripts in `spec/tabacus_tools/viewer/assets`
at `106e837`. At the correction, `changes.js` detected the change from
ID 2 to 6. Both cards and routes in `summary.js` said “Pay Alex $60”.
The avatar function in `views.js` used ID modulo four.
Both produced an A with class `a2`. Other pairs
can differ. Renaming the second Alex to Alex K changed both texts.

In a diagnostic run we deliberately expected the old recipient after the
correction. The ID check correctly failed. The
[Casebook report](../../../casebook/reporting/text.py) said “expected
Maya to Alex $60.00, found Maya to Alex $60.00.” The viewer’s
check text in `checks.js` likewise
described both sides as “Maya pays Alex $60”.

These checks ran separately in Node with a document stand-in.
Finding verification checks identities and transfers.

## 2026-12-17 · Research · Testing the self-payment check

We simulated rejecting an otherwise valid payment when the two display
names were equal, in an isolated process. All 40 accepted stories passed
with this mistake. The old-recipient replay caught the rejection at step
20, when Alex 2 paid Alex 6. The direct route still worked. Both passed
under the ordinary rules.
