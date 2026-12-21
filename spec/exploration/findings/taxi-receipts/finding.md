+++
kind = "coverage"
example = "expenses.two_taxi_receipts"
+++

# Checking the second taxi receipt reverses who owes $5

Maya and Jo take turns paying for taxis. Both fares start at $40.
When Jo fixes the ride home, Maya owes her $5. When Jo fixes the
outward ride too, Jo owes Maya $5.

## Story

The friends enter estimates on Saturday. On Sunday Jo checks the
receipts in reverse order. She paid $50 to get home and Maya paid
$60 to get there. Nobody sends money between edits.

## Rule

The sole payer of [each expense](../../../design/expenses.md#corrections)
covers its revised charge. After both edits each friend bears $55.
Only Maya paid more than that. The [model](../../../tabacus_rules/ids.py)
identifies each expense in the Circle by its ID, which survives an edit.

## Comparison

The [accepted correction examples](../../../scenarios/expenses/test_charge_corrections.py)
can’t distinguish a lookup by expense ID from picking the first or
last bill in the Circle. All 40 accepted stories passed both simulated
mistakes.

The [two rides](cases.py) catch each mistake with four ledger entries.
Always editing the first bill asks Jo to pay the first $5 instead of
Maya. Always editing the last bill leaves Maya owing $10 at the end.

In `expenses.flat_fare_each_way`, Maya pays $40 both ways.
The return fare differs from the first entry only by ID. With
the first ID, retrying the entry fails even if Maya changes the
fare to $44 or the date to Friday. Jo owes $20 after each retry
and $40 once the second ride is entered.

All 40 accepted stories passed three simulated mistakes on entry.
Matching every field except ID loses the second ride. Checking
uniqueness by ID and amount allows the $44 retry. Checking ID
and date instead counts Friday’s copy as another $40 charge.

## Limit

The reference model gets both stories right. The [dinner research](../duplicate-charge-with-two-payers/cases.py)
also catches the two lookup errors. The taxi stories use two genuine
charges and require no workaround for a duplicate. They assume the
caller supplies the IDs.
