+++
kind = "coverage"
example = "expenses.round_the_revised_total"
+++

# Restoring the $100 pool fee should restore both $50 payments

Ana owes $50 throughout. When Cy takes a cent off the charge,
Ana’s suggested recipient changes to Dev. Putting the cent back
returns her to Cy.

## Story

Ana and Bo share the monthly pool fee equally. Cy and Dev each pay
$50 on their cards. Dev first tries lowering the total alone.
Cy then enters $49.99 for his own card. After checking the receipt,
he restores the original amounts. Nobody has sent a reimbursement.

## Rule

A [charge correction](../../../design/expenses.md#corrections)
recalculates [shares of the full cost](../../../design/splits.md#rounding).
At $99.99 Ana gets the odd cent by member ID. The two credits now
match the two debts in just one order. Back at $100 the
[same balances and member IDs](../../../design/settlement.md#recipients)
give the same plan as before.

| Charge | Ana pays | Bo pays |
| --- | --- | --- |
| $100 | Cy $50 | Dev $50 |
| $99.99 | Dev $50 | Cy $49.99 |
| $100 again | Cy $50 | Dev $50 |

## Comparison

The [accepted charge corrections](../../../scenarios/expenses/test_charge_corrections.py)
leave no odd cent to reassign. All 40 accepted scenarios passed these
four local changes. The [pool story](cases.py) caught each one.

- Subtracting a separately rounded penny from the first shares
  leaves Ana owing $49.99 and both paying the wrong people.
- Adding a separately rounded penny on the way back gives Ana $50.01.
- Reusing $50 and $49.99 as weights on the named split also gives Ana
  $50.01. Both mistakes leave three transfers to make.
- Ignoring an edit that matches the original receipt leaves the
  $99.99 charge in effect.

The accepted parking story rejects an increase without revised
contributions. The pool story also checks a **decrease**. Dev’s
first attempt fails because the two $50 slips no longer fit.
Choosing the editor’s card to absorb a reduction passed all 40
accepted and 210 earlier research stories. That would lower Dev’s
credit to $49.99 and keep Ana paying Cy even though Cy’s card
was the one the friends meant to change.

## Limit

The model passes. This checks corrections before reimbursement.
The middle list depends on Cy being the one to lower his amount.
