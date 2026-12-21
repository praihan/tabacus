+++
kind = "coverage"
example = "home.correct_rent"
control = "home.correct_power"
+++

# Two 50/50 agreements start the same day. Which one changes who pays $100?

Changing Jo’s share to a quarter leaves her $100 to collect if the
correction is for rent and $100 to pay if it’s for electricity.

## Story

Rent and Power each start October 1 with equal shares. Maya pays
$1,000 for the apartment and $200 for electricity. Jo sends her $450
toward both. That leaves Jo owing $150 before the correction.

## Rule

Each bill uses the latest eligible definition of [its own named
split](../../../design/splits.md#dates).
Two agreements can share a start day and the same participants and
weights while remaining independently editable.

## Comparison

The [replays](cases.py) change only the agreement Jo corrects.

| Corrected split | Reduction in Jo’s share | After $450 paid |
| --- | ---: | --- |
| Rent | $250 | Jo collects $100 |
| Power | $50 | Jo owes $100 |

The [accepted late-terms story](../../../scenarios/splits/test_bill_dates.py)
protects a one-off lunch from a Meals change. No accepted Circle uses
two named splits. The new checks catch [mistakes in both lookup and editing](notes.md).

In `home.power_needs_its_own_terms`, Rent covers September but
Power starts in October. The September electricity bill is rejected.
Falling back to Rent would charge Jo $100. Adding the missing
September Power terms lets Maya save the bill with Jo owing $50.
The October bill still charges Jo $150.

## Limit

The reference model keeps the two agreements separate. The errors
were introduced temporarily in isolated tests to measure coverage.
