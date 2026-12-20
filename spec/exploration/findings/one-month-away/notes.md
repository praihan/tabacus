# When entering the last date first helps

## 2026-12-20 · Research · Two months with different drivers

The original one-month exception ends with a return to the agreement
already on record. Entering that return first never changes a share.
The two-driver replays also start from equal halves, but now two
consecutive months each have their own driver.

In the public rules API we tried all six orders of those three dates
with the [same bills and reimbursement](cases.py). After each save
we recorded the entire suggestion if there was one. Below, each entry
names the sender. The other driver received the payment.

| Order by month number | First save | Second save | Third save | Total |
| --- | --- | --- | --- | ---: |
| 9, 10, 11 | Jo $450 | Maya $600 | Jo $150 | $1,200 |
| 9, 11, 10 | Jo $450 | Maya $150 | Maya $300 | $900 |
| 10, 9, 11 | Maya $300 | Jo $150 | Jo $150 | $600 |
| 10, 11, 9 | Maya $300 | Jo $150 | Jo $150 | $600 |
| 11, 9, 10 | None | Jo $300 | Maya $300 | $600 |
| 11, 10, 9 | None | Maya $150 | Jo $150 | $300 |

We also replayed each order without any further payments. Both
drivers always finished settled. Jo’s September and half of November
total $450. Maya’s October and half of November cost the same.

The bounds cover entering each of these three definitions exactly
once and settling fully after each entry. They do not cover a change
to the amounts paid, different dates or extra intermediate terms.

## 2026-12-20 · Research · Why the opening balance matters

Consider a separate two-month season. The ledger starts with halves.
Maya paid $300 each month. She used the space alone in September and
Jo took one of the ten days in October. Lee enters those missing terms.
Jo’s final share is $30.

| Jo paid before Lee starts | September saved first | October saved first |
| --- | --- | --- |
| $30 | Maya sends $30, Jo returns $30 | Jo sends $150, Maya returns $150 |
| $300 | Maya sends $300, Jo returns $30 | Maya sends $120 and then $150 |

After Jo sent $30 the drivers were already even in reality. Neither
order avoids sending money back and forth. Waiting for both dates
does. In `parking.october_after_half` and
`parking.september_after_half` the original ledger was settled.
October first now saves $60 and moves only the $270 refund Jo needs.

### Starting from a settled ledger

Assume only two people have financial stakes. Hold all bills fixed.
Add or correct each dated definition once and settle after each save.

Every bill affected by one save goes from the same old proportions
to the same new proportions. With two participants, a larger fraction
of a fixed price cannot round to a smaller share. Each person’s shares
therefore all move in the same direction or stay unchanged on that
save. The transfer covers the sum of the individual changes in one
person’s shares, measured without signs.

Each bill must move at least the distance from its starting share
to its final share. Entering the dates from last to first reaches
that lower bound. Each later boundary is in place before an earlier
change can reach past it. Each bill changes at most once.

With an open balance the first save can offset an earlier debt.
After settling that first save, the same argument applies to what
remains. To minimize the total, it suffices to compare each possible
first save followed by the other dates from last to first. The
argument concerns money moved, with no guarantee about the number
of payments.

## 2026-12-20 · Research · Three people share two passes

Maya pays $100 and $75 for two 14-day passes. The original agreement
allocates two days to Maya, six to Jo and six to Lee on each pass.
Jo and Lee each send Maya $75. Everyone is settled.

Jo enters the actual days used. The first pass went 2, 4 and 8.
The second went 1, 4 and 9. The drivers settle after each save.

| Which pass Jo enters first | After the first save | After the second save |
| --- | --- | --- |
| $75 pass | Lee pays Maya $5.36 and Jo $10.71 | Lee pays Jo $14.28 and Maya pays Jo 1¢ |
| $100 pass | Lee pays Jo $25 | Lee pays Maya $5.35 |

The earlier terms still give Maya two days. Yet applying them to
both passes raises her first share from $14.28 to $14.29 and lowers
her second from $10.72 to $10.71. Her
[remainder](../../../design/splits.md#rounding) is 4/7 of a cent
on the first pass and 3/7 on the second. The other drivers’ remainders
both pass hers on the second bill and fall below hers on the first.

Without rounding, the argument for two drivers would work for any
number. On one save each driver’s fraction moves in the same direction
on every affected pass. The payment total is half the sum of all
absolute changes in shares, since one person’s increase covers another’s
decrease. With rounding, changes on different passes can cancel for
one driver. Entering the later terms first prevents that cancellation.

In a separate public API check, waiting for both saves left Lee
paying Jo $25 and Maya $5.35.
