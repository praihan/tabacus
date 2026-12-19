# Keeping the year in annual agreements

## 2026-12-17 · Research · Three independent uses of the year

In separate tests we replaced each full calendar date with just
the month and day for one of the following operations at a time.

| Operation changed | What the [two replays](cases.py) detected |
| --- | --- |
| Check for a duplicate start date | The January 2026 definition was rejected at fixture step 2. |
| Look up the latest definition for the bill | The January night used the earlier agreement. The initial suggestion wrongly returned $200 to Jo. |
| Correct a definition | Both agreements changed to halves. The group appeared settled. |

The lookup kept the first matching definition when the two month
and day values tied. The correction test updated every definition
of the same split with that month and day. All 40 accepted stories
and 122 research replays then present passed each isolated change.

## 2026-12-17 · Research · Event title and receipt

Both edits were recorded January 2, 2026 at 18:00 UTC. In Node we ran
the original viewer’s event title, receipt and change functions on the embedded
evidence with a document stand-in. Both titles read “Maya corrected
the Jan 1 cabin split to equal shares”. The details gave the year
and the explanation named the correct night and counted the $400.
This was a text check separate from Casebook and browser layout.
