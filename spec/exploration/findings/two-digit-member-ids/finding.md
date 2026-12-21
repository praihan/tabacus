+++
kind = "coverage"
example = "dinner.ten"
control = "dinner.nine"
+++

# Sorting member IDs as text sends two $100 payments to the wrong friends

Zoe should pay Cy and Alex should pay Dev. Reading ID 10 as coming
before ID 2 swaps their recipients. Everyone’s balance stays correct,
and all 40 accepted stories miss the swap.

## Story

Four friends share a $400 dinner equally. Cy and Dev cover $200 each.
Cy later corrects his card charge by a penny. The friends settle up.
Next month Zoe and Alex cover a second $400 dinner.

## Rule

[Member order](../../../design/groups.md#identity) ranks the
[integer IDs](../../../tabacus_rules/ids.py) from lowest to highest.
Zoe has ID 2, Cy 3 and Dev 4. Alex follows all three whether his
ID is 9 or 10.

The [settlement comparison](../../../design/settlement.md#ties)
uses sender order first and then recipient order. Zoe and Cy should
pair up both times. The [rounding rule](../../../design/splits.md#rounding)
also gives Zoe the extra cent on the corrected receipt.

## Comparison

Only Alex’s ID at creation changes between the [two replays](cases.py).
We simulated text ordering in each calculation separately.

| Mistake | First wrong result with Alex at ID 10 |
| --- | --- |
| Compare sender IDs as text | Zoe pays Dev and Alex pays Cy. |
| Compare IDs as text when rounding | Alex gets the extra cent. |
| Compare recipient IDs as text | At the next dinner Cy pays Alex and Dev pays Zoe. |

All three mistakes pass the ID 9 control. The accepted [tie-break](../../../scenarios/settlement/test_plans.py)
and [rounding](../../../scenarios/expenses/test_rounding.py) stories
use single-digit IDs.

In `dinner.twelve`, Ana covers a $100 pizza order for twelve diners.
IDs 1 to 4 take $8.34 each. The others take $8.33. Lee, ID 12,
owes $8.33 and should be on the list of eleven reimbursements.
Bo pays first, leaving ten suggestions and $83.32 due to Ana.
Lee’s payment remains on the list.

## Limit

The model passes all three replays. The [isolated tests](notes.md)
changed the comparison order in memory. The friends followed the revised
list after the first dinner. The second dinner ends with a new list.
