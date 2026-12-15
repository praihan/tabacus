+++
areas = ["splits", "payments", "settlement"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "rehearsal.latest_first_three_transfers", event = 7, member_id = 2 }
control = { story_id = "rehearsal.earliest_first_two_transfers", event = 4, member_id = 2 }
+++

# Correcting Sunday first makes Jo reimburse Maya twice

Maya pays $60 for each rehearsal. Saturday was shared by Maya and Jo, Sunday by Jo
and Leo. Both initially show Maya alone.

## Expectation

The model expected Jo and Leo to pay Maya once each after both corrections.

## Rule

A new definition changes every relevant booking until the next definition. [Named
splits](../../../tabacus-rules-of-engagement.md#named-split-definition)

## Comparison

Paying after each edit with Sunday first means Jo sends $30 twice. With Saturday
first Jo sends $60 once. Either route moves $90 in total. [Replays](cases.py)

## Limit

If everyone waits, the order of these edits no longer matters.

## Takeaway

Waiting for both corrections removes the effect of save order on Jo’s payments.
