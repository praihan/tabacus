+++
kind = "coverage"
example = "workshop.first_day"
control = "workshop.day_after"
+++

# January’s agreement gives Lee two payments to make in December

Lee saves a change on December 15 that starts in three weeks.
The household was settled. Lee now owes $150 to Maya and $150 to Jo
for a class they already paid for.

## Story

Maya prepays $900 on December 12. She enters the invoice using
its January 5 workshop date. Jo reimburses her $450 under their
equal split. On December 15 Lee adds terms dividing workshops equally
among all three from January 5.

## Expectation

An independent agent predicted the three $300 shares before replay.
It was unsure when Lee would see an amount to pay.

## Rule

A [saved change applies immediately](../../../design/rules-of-engagement.md#groups-and-members).
The [bill date](../../../design/rules-of-engagement.md#dates-and-corrections)
selects the agreement, even when that date is still ahead.

## Comparison

The [replays](cases.py) keep both December payments and the invoice
date fixed. With a January 5 start, Jo’s $450 transfer exceeds her
new share by $150. Starting January 6 leaves everyone settled.

The [accepted date examples](../../../scenarios/splits/test_bill_dates.py)
cover bills entered on time or late. All 40 accepted stories passed
when we [simulated delaying the new agreement](notes.md) until its
start date. The January 5 replay caught it.

## Limit

Both payments have happened. The invoice date is explicit. The
suggestions give Lee no payment deadline.
