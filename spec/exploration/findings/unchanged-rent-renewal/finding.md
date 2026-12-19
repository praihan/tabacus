+++
kind = "coverage"
example = "rent.renew_on_bill_date"
control = "rent.renew_day_after"
+++

# A 50/50 renewal can decide who sends the next $50

Entering another 50/50 agreement leaves both balances unchanged. Its
start date later determines whether Jo collects $50 or pays $50.

## Story

Maya pays $1,000 rent on the first of September, October and November.
Jo sends her $1,400. The ledger has Jo covering half the rent from
September and a quarter from November, so Jo has $150 to collect.

Jo enters the missing October renewal at 50/50. Maya then corrects
the September agreement. Jo’s share was supposed to be 60%.

## Rule

A bill uses the [latest definition effective on its date](../../../design/rules-of-engagement.md#dates-and-corrections).
Two definitions with the same weights can have different effects on
future corrections.

## Comparison

Both [replays](cases.py) keep November at $250 and credit Jo $1,400.

| Renewal | Months corrected | Jo's total | Result |
| --- | --- | ---: | --- |
| October 1 | September | $1,350 | Collect $50 |
| October 2 | September and October | $1,450 | Pay $50 |

The [accepted correction story](../../../scenarios/splits/test_corrections.py)
uses different weights in the next definition. All 40 accepted stories
still passed when a [simulated mistake](notes.md) discarded a repeated
agreement. Both new stories caught it.

## Limit

The current model preserves the renewal. These replays test two possible
start dates for a newly entered agreement. They do not move an existing
definition.
