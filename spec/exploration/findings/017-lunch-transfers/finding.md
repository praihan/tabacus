+++
areas = ["settlement", "payments"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "lunch.equal_orders_unequal_transfer_counts", event = 2, member_id = 1 }
control = { story_id = "lunch.two_transfers_each", event = 2, member_id = 1 }
+++

# Ana makes twelve bank transfers while Bo makes four for the same lunches

Ana and Bo each order $30 of lunch every week. Cy and Dev advance $10 each and Eli
advances $40.

## Expectation

The model allowed a three-to-one split of the work in either direction.

## Rule

The planner minimizes the group’s payment count and breaks ties by IDs and amounts.
[Settlement](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

## Comparison

Ana makes three transfers to Bo’s one, or twelve versus four over four identical
weeks. Starting with $20 from Ana to Eli permits two each. [Replays](cases.py) ·
[Notes](notes.md)

## Limit

Equal effort is a possible preference. The prediction expressed no preference for it.

## Takeaway

A plan with the same total number of payments can split the weekly work evenly
between Ana and Bo.
