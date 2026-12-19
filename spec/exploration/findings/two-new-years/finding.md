+++
kind = "coverage"
example = "cabin.earlier_year"
control = "cabin.later_year"
+++

# Which January 1 did Maya correct? Jo could owe $100 or collect $100

Two cabin agreements start a year apart. The viewer gives both
corrections the same event title. Opening the receipt reveals
which year changed and explains the opposite $100 payments.

## Story

Maya covers two $400 nights. Jo pays a quarter on December 31, 2025
and three quarters on January 1, 2026 under the annual agreements.
Her $400 transfer settles both. Maya then corrects one year’s
agreement to equal shares.

## Rule

The [bill date](../../../design/rules-of-engagement.md#dates-and-corrections)
selects the latest eligible definition using the full date.
The January bill is entered first. Correcting the earlier agreement
can change only the December bill.

## Comparison

In the [replays](cases.py) the same $400 payment counts throughout.
Correcting 2025 raises Jo’s December share by $100. Correcting 2026
lowers her January share by $100.

The [accepted date checks](../../../scenarios/splits/test_bill_dates.py)
stay within one year. All 40 accepted stories passed three different
[simulated mistakes](notes.md) that omitted the year. Both new
replays caught all three.

## Limit

The reference model uses the full date correctly. The shortened
event title is specific to the research viewer. The receipt and
balance explanation still distinguish these edits.
