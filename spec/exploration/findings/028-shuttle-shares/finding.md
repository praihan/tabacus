+++
areas = ["splits", "expenses", "payments"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "shuttle.five_riders_after_transfers", event = 7, member_id = 3 }
control = { story_id = "shuttle.two_pledges_after_transfers", event = 7, member_id = 3 }
+++

# Two identical shuttle edits can leave Leo collecting $12 or already settled

Maya pays $120 for a shuttle. Jo and Leo each submit a change giving themselves a $60
share. Leo saves last. Jo sends $30 and Leo sends $60 to Maya.

## Expectation

Separate predictions expected $48 each for two pairs of seats or $60 each for two
sponsors.

## Rule

Each edit replaces the entire dated definition. [Named
splits](../../../tabacus-rules-of-engagement.md#named-split-definition)

## Comparison

Counting five riders leaves Jo owing Maya $6 and Leo $12. Honoring two $60 pledges
leaves Jo owing Maya $30 and Leo settled. [Replays](cases.py)

## Limit

The same saved proportions cannot reveal the family’s agreement.

## Takeaway

Identical edits can represent guest counts or fixed pledges. Only one agreement
leaves Leo entitled to $12.
