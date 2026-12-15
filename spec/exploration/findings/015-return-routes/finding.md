+++
areas = ["expenses", "payments", "settlement"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "supplies.mix_bank_return_with_suggestions", event = 15, member_id = 3 }
control = { story_id = "supplies.reverse_actual_payments", event = 15, member_id = 3 }
+++

# Dev received Cy’s $10 but the return goes to Bo

After an extra $80 store entry has been reimbursed, the group zeroes the duplicate.
Dev wants to reverse the $10 received from Cy.

## Expectation

The model would reverse all four extra bank transfers.

## Rule

The shortest plan settles current balances. It can send a return to a different
member.
[Settlement](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

## Comparison

The plan sends Dev’s $10 to Bo. If Dev pays Cy while others follow the plan, Cy must
pass $10 to Bo. Reversing all four transfers works. [Replays](cases.py) ·
[Notes](notes.md)

## Limit

The duplicate is an internal entry. No merchant issued a refund.

## Takeaway

Reversing the bank payments and following the new plan both work. Mixing them gives
Cy an extra transfer.
