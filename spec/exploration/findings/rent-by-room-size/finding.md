+++
kind = "coverage"
example = "expenses.room_areas"
+++

# Jo’s smaller room leaves her $50 to collect

Jo sends Maya $800 before rent is due. If both room sizes were
capped at 100, Tabacus would tell Jo to send another $100.
Their agreed weights give Jo a $50 credit.

## Story

Maya pays $1,800 for a month’s sublet. The two friends have agreed
to split this bill by bedroom area. Maya’s room measures 175 square
feet and Jo’s measures 125.

## Rule

The friends enter [whole-number weights](../../../design/splits.md#methods).
Each of the 300 units costs $6. The shares come to $1,050 and $750
exactly. Jo’s [advance](../../../design/payments.md#recording) counts
in full, so Maya owes her $50.

## Comparison

The [accepted rounding stories](../../../scenarios/expenses/test_rounding.py)
use small weights. All 40 accepted stories passed when I capped each
weight at 100 on splits totaling more than 100. The
[room sizes](cases.py) caught the two $900 shares. Reducing the
weights to 7 and 5 first would hide that error.

The same story caught another mistake that passed all 40. Converting
the weights to 58.33% and 41.67% before [rounding the shares](../../../design/splits.md#rounding)
would give Jo only $49.94 back.

In `splits.correct_room_sizes`, Maya starts a [named agreement](../../../design/splits.md#changes)
with the room sizes reversed. Her entry lists Maya 125 and Jo 175.
Jo corrects it to Jo 125 and Maya 175. Her $250 debt becomes the
same $50 credit as in the one-off split.

All 40 accepted stories and 210 earlier research stories missed
[two errors](notes.md) that ignored the change in who had which
room. Either mistake would still ask Jo to send $250.

## Limit

The model passes. The friends supply the two weights themselves.
The example assumes no area calculation or percentage entry feature.
