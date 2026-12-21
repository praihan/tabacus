+++
kind = "coverage"
example = "utilities.last_day_away"
control = "utilities.first_day_back"
+++

# A late October power bill leaves Jo $10 to collect. A November bill leaves her $40 to pay.

Correcting the gas bill alone would miss the second half of the job.
The housemates need that correction to cover a late October power bill
even after they have agreed to different terms for November.

## Story

Jo pays $80 for gas. The housemates correct Utilities because Jo owes
only a quarter for October. Maya now owes Jo $60. They return to
halves on November 1. On November 2 Maya enters a $200 power bill.

## Rule

The [expense date](../../../design/splits.md#dates) selects the
agreement. The [corrected weights](../../../design/splits.md#changes)
apply to every bill using the October definition, including bills
entered later.

## Comparison

Only the date on the power bill changes in the [two stories](cases.py).

| Power bill | Jo’s share | After her $60 gas credit |
| --- | ---: | --- |
| October 31 | $50 | Collect $10 |
| November 1 | $100 | Pay $40 |

The [accepted correction](../../../scenarios/splits/test_corrections.py)
checks bills already entered. In the [accepted bill after a correction](../../../scenarios/splits/test_bill_dates.py)
the agreement had no expenses when it changed.

Loading October’s original halves on late bills failed the first
story. Carrying the corrected quarter forward into November failed
the second. Rebuilding the agreements from their original entries
when November starts failed both on gas. All 40 accepted and 210
earlier research stories passed each simulated mistake.

## Limit

The model passes both stories. The housemates chose the dates
and shares. The time Jo spent away does not set her share automatically.
