+++
areas = ["groups", "payments", "settlement"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "circles.pay_the_difference", group_key = "home", event = 2, member_id = 2 }
control = { story_id = "circles.difference_in_one_circle", event = 3, member_id = 2 }
+++

# Jo sends the agreed $20 difference. Both Circles still ask for $50.

Jo owes Maya $70 for a Home lamp. Maya owes Jo $50 for a Studio microphone. They
agree to settle both with $20 to Maya.

## Expectation

The model expected one transfer to settle both purchases.

## Rule

Each Circle counts only its own payments and expenses. [Groups and
members](../../../tabacus-rules-of-engagement.md#groups-and-members)

## Comparison

Recording $20 at Home leaves $50 due in each Circle in opposite directions. The same
entries together settle in one Circle. [Replays](cases.py)

## Limit

Their private agreement to offset the two debts lives outside the ledger.

## Takeaway

A single net transfer cannot settle two opposite Circle debts while each receipt
stays in its own Circle.
