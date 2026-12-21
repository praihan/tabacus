+++
kind = "coverage"
example = "expenses.takeout_for_three"
+++

# Jo has already paid for her meal

Lee cannot list Sam on either side of the $60 takeout receipt.
Silently dropping Sam from the split would leave Jo owing $10.
With the three diners recorded correctly, only Lee owes Maya money.

## Story

Maya pays $40 and Jo pays $20. Lee enters Sam in Jo’s place on
the second card, then in Lee’s own place among the diners. Neither
attempt enters the ledger. Lee can reuse the expense ID to enter the
right people and the three $20 shares.

## Rule

The [payers](../../../design/expenses.md#recording) and
[participants](../../../design/splits.md#agreements) must belong
to [the Circle](../../../design/groups.md#membership). Sam does not.
The person entering the receipt can owe a share without paying the
merchant.

## Comparison

The accepted checks cover [a replacement payer](../../../scenarios/expenses/test_charge_corrections.py)
and [a correction to a named split](../../../scenarios/splits/test_corrections.py).
The [takeout story](cases.py) tries each role on the first entry of a
one-off expense.

In separate local trials I let the recorder take credit for an unknown
payer’s contribution or removed an unknown diner before dividing the cost.
All 40 accepted scenarios passed each time. Takeout caught both mistakes.
The first leaves Jo owing Maya $20 and the second $10. The correct entry
leaves Jo settled and Lee owing Maya $20.

In `expenses.meal_counts`, the same two cards cover six $10 meals.
Jo takes two and Lee takes four. Entering zero or −2 for Lee fails
the [whole-number weight rule](../../../design/splits.md#methods).
The corrected order leaves Lee owing Maya $40 and Jo settled.
Silently excluding Lee would charge Jo for all six meals.

## Limit

The model rejects all four invalid entries. These cases exercise
what the ledger accepts. They assume someone can supply an outside ID
or a nonpositive count.
