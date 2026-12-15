+++
priority = "routine"
areas = ["payments", "settlement"]
kind = "coverage"
expectation_source = "independent"
example = { story_id = "tickets.full_payment_settles_neither_member", event = 2, member_id = 1 }
control = { story_id = "tickets.pay_dev_in_full", event = 2, member_id = 1 }
+++

# Ana pays the full $10 suggestion and still owes $50

Ana and Bo owe $60 and $40 for tickets. Cy advanced $20, Dev $50 and Eli $30. Ana
sends the full suggested $10 to Cy.

## Expectation

The model expected Ana to pay Dev $50 and Bo to pay Cy $10 and Eli $30. It allowed
other routes.

## Rule

The planner minimizes transfers across the whole group. One instruction may cover
only part of each balance.
[Settlement](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

## Comparison

Ana still owes $50 and Cy can collect $10. Paying Dev $50 first settles Dev. Either
full payment preserves the remaining list. [Replays](cases.py) · [Notes](notes.md)

## Limit

No other entries intervene. In the accepted [payment order case](../../../scenarios/settlement/test_payment_order.py)
the recipient settles, so it misses this combination.

## Takeaway

Add a Casebook check for both outstanding balances and the exact unpaid instructions
after a full payment.
