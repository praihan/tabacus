# Which two events are on screen?

## 2026-12-17 · Research · One marked payment and two local histories

The table shows Jo’s amounts due in dollars after each attempt.
Both stories enter the two bills in the same order. All three
later entries have the same recording instant, noon UTC on Friday.

| After attempt | Paint recorded last, Home / Studio | Paint recorded first, Home / Studio |
| --- | ---: | ---: |
| 1 | 60 / 0 | 60 / 0 |
| 2 | 60 / 60 | 60 / 60 |
| 3 | **0 / 60** | 60 / 0 |
| 4 | 60 / 60 | **0 / 0** |
| 5 | 60 / 0 | 60 / 0 |

Bold marks the lamp payment. Both [stories](cases.py) check both
balances and histories there and the final plans. The sequences of
snapshots within each Circle are identical.

### Checking the original viewer

We rendered both runs together. In Node with a minimal document stand-in,
we loaded the scripts in `spec/tabacus_tools/viewer/assets` at `106e837`
in the order in `scripts.json` and invoked each variation's change handler.
We selected Studio, then Home, and inspected saved positions and account text.

In both runs the original controller in `viewer.js`
showed Home 2, Studio 2 and Home 2. Each showed “Jo paid Maya $60”,
$0 and no suggestion. With no Studio focus, `openReplay` selected its
last event. The marked payment in `lamps.paint_last` requires Studio 1.
The Python test `test_casebook_and_viewer_show_the_same_attempt_in_the_right_circle`
stopped before the selector change. The JavaScript check used no browser.
