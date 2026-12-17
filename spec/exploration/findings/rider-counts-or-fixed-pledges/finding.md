+++
kind = "surprise"
example = "shuttle.five_riders_after_transfers"
control = "shuttle.two_pledges_after_transfers"
+++

# Two identical shuttle edits can leave Leo collecting $12 or already settled

Identical edits can represent guest counts or fixed pledges. Only one agreement
leaves Leo entitled to $12.

## Story

Maya pays $120 for a shuttle. Jo and Leo each submit a change giving themselves a $60
share. Leo saves last. Jo sends $30 and Leo sends $60 to Maya.

## Expectation

One independent prediction put the cost at $48 per pair of seats. Another put it
at $60 per sponsor.

## Rule

Each edit replaces the entire dated definition. [Named
splits](../../../tabacus-rules-of-engagement.md#named-split-definition)

## Comparison

Counting five riders leaves Jo owing Maya $6 and Leo $12. Honoring two $60 pledges
leaves Jo owing Maya $30 and Leo settled. [Replays](cases.py)

## Limit

The same saved proportions cannot reveal the family’s agreement.
