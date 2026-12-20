+++
kind = "surprise"
example = "studio.block_start"
control = "studio.days"
+++

# Adding Jo’s two studio days can leave the $60 payment going the wrong way

Jo should pay Maya $60. The ledger still asks Maya to pay Jo $60
after Jo adds the missing agreement. The studio charged by the day
and Maya entered its invoice in two five-day blocks.

## Story

Maya pays $600 for October 1–10 at $60 a day. Whoever uses the
studio covers that day. The artists enter Maya alone from October 1
and both equally from October 6. Jo sends Maya $150. She also buys
Maya a $60 lamp, so she has $60 to collect.

They remember that Jo took the studio alone on October 4 and 5.
Jo enters her solo agreement from October 4. The existing October 6
agreement ends it at the right time.

## Rule

Each [expense date](../../../design/expenses.md#recording)
selects [one agreement](../../../design/splits.md#dates) for the
entire amount. The first $300 block takes either Maya’s terms or
Jo’s. Neither choice assigns Jo just the two days she used.

## Comparison

All three [replays](cases.py) start with the same $150 reimbursement
and $60 lamp credit. The table shows what happens when Jo adds the
missing date.

| Invoice entries | Jo’s studio share | Suggested payment |
| --- | ---: | --- |
| October 1 and 6, $300 each | $150 | Maya pays Jo $60 |
| October 5 and 10, $300 each | $450 | Jo pays Maya $240 |
| Each day, $60 | $270 | Jo pays Maya $60 |

In `studio.block_start` Maya then reduces the first entry to $180
and adds $120 dated October 4. That gives the daily result with three
entries. No money changes hands during the correction.

## Limit

The daily price and agreement come from the artists. Splitting a
single invoice into ledger entries is their workaround. Once the
dates are known, [one entry per period](notes.md) suffices here.
