+++
areas = ["payments", "splits", "settlement"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "gift.sibling_pays_ticket_buyer", event = 3, member_id = 2 }
control = { story_id = "gift.sponsor_bears_ticket_cost", event = 4, member_id = 2 }
+++

# Jo is asked to repay her own birthday present

Maya buys Jo a $60 theater ticket. Jo originally agreed to pay. Leo sends Maya the
money as a birthday gift for Jo.

## Expectation

The model expected all three to be settled without Jo sending anything.

## Rule

A payment credits its sender. It leaves the expense allocation intact.
[Payments](../../../tabacus-rules-of-engagement.md#payment)

## Comparison

Recording Leo’s transfer alone leaves Jo owing Leo $60. Assigning the ticket cost to
Leo settles all three. [Replays](cases.py) · [Notes](notes.md)

## Limit

The gift agreement comes from the family. A fixed gift also needs review if the price
changes.

## Takeaway

The bank transfer identifies who sent money. The expense split determines who
ultimately bears the gift.
