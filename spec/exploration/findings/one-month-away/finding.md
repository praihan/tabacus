+++
kind = "surprise"
example = "parking.date_order"
control = "parking.all_dates"
+++

# Correcting parking can move $1,200 between housemates who were already even

Jo and Maya each end up covering $450, exactly what they had already
paid. Following the suggestions after each save moves $600 each way.
Waiting for all three dates leaves nothing to send.

## Story

Maya pays $300 a month for parking. Jo sends Maya $450 for half of
September through November. Their housemate Lee learns they actually
took turns. Jo had the space in September, Maya in October and they
shared in November. Lee enters those terms in three separate saves
on Saturday.

## Rule

A [dated definition](../../../design/splits.md#dates) applies until
the next one starts. Each [save takes effect immediately](../../../design/ledger.md#edits).
When Lee starts with September, Jo briefly has the full $900 to
cover. Her $450 payment still counts. If she sends the other $450,
changing October and November to Maya’s months gives Jo $600 to
collect. Restoring November to halves puts $150 back on Jo’s list.

## Comparison

The [replays](cases.py) start with the same $450 reimbursement.

| Dates entered | What the housemates send after each save | Total after the original payment |
| --- | --- | ---: |
| September, October, November | Jo $450, Maya $600, Jo $150 | $1,200 |
| November, October, September | Nothing, Maya $150, Jo $150 | $300 |
| September, October, November with both drivers waiting | Nothing | $0 |

[None of the six orders](notes.md) avoids an interim payment if
the drivers settle after each save.

For **one month away** in `parking.start_first`, Maya alone covers
September. She sends $450 and Jo sends $300 back. Entering the
October return to halves first in `parking.end_first` lets Maya
settle with a single $150 payment. So does waiting in `parking.wait`.

For two drivers who start settled, [latest date first](notes.md)
always minimizes money moved under these conditions. An opening
balance can reverse that advice. In `parking.october_after_thirty`
and `parking.september_after_thirty`, Jo has paid her actual $30
share but still owes $270 on the ledger. October first moves $300.
September first moves $60.

With **three drivers**, even a settled start gives no such guarantee.
In `parking.later_pass_first` and `parking.earlier_pass_first` they
update two parking passes. Latest first takes four transfers totaling
$30.36. Earliest first takes two totaling $30.35 because
[Maya’s rounding changes cancel](notes.md).

## Limit

The extra transfers require acting between saves. All entries are
correct for their start dates. No one follows an outdated list.
The replays do not establish whether members would settle while the
editor was still working.
