+++
priority = "routine"
areas = ["expenses", "payments", "settlement"]
kind = "coverage"
expectation_source = "independent"
example = { story_id = "cards.keep_one_whole_charge", event = 3, member_id = 2 }
control = { story_id = "cards.keep_both_contributions", event = 4, member_id = 2 }
+++

# Keeping just one copy of a $90 dinner can cost Jo $20

Maya pays $70 and Jo $20 for a dinner split with Leo. Each enters the entire $90 as
their own payment.

## Expectation

The model would check both slips and credit both payers on a single expense.

## Rule

A charge can have multiple contributions. Each saved expense counts separately.
[Expenses](../../../tabacus-rules-of-engagement.md#expense)

## Comparison

Zeroing Jo’s entry alone leaves Jo owing $30. Restoring both contributions reduces
that to $10. Leo owes $30 either way. [Replays](cases.py)

## Limit

An identical amount and date can also describe two genuine purchases.

## Takeaway

Test that correcting a duplicate preserves both actual contributions and each diner’s
share.
