+++
areas = ["payments", "settlement"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "books.ana_bank_first_changes_cys_recipient_twice", event = 2, member_id = 3 }
control = { story_id = "books.bo_bank_first_preserves_cys_recipient", event = 2, member_id = 3 }
+++

# Cy’s $10 changes destination between two bank confirmations

Ana, Bo and Cy order $50, $20 and $10 of books. Dev and Eli advance $40 each. Cy sees
$10 to Dev. Ana sends Eli $10 and Bo sends Dev $10.

## Expectation

The model expected Cy to pay Dev.

## Rule

The planner recomputes the whole list at each confirmed installment.
[Settlement](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

## Comparison

If Ana’s bank clears first, Cy’s $10 switches to Eli and back. If Bo’s clears first
it stays with Dev. [Replays](cases.py) · [Notes](notes.md)

## Limit

Only the order of confirmation changes. Cy’s debt stays at $10.

## Takeaway

Comparing only the first and last plans hides a temporary change in Cy’s recipient.
