+++
priority = "routine"
areas = ["splits", "payments"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "meals.saturday_terms_reopen_breakfast", event = 7, member_id = 3 }
control = { story_id = "meals.one_off_dinner", event = 7, member_id = 3 }
+++

# A dinner agreement can reopen a breakfast everyone paid for

Leo shared Saturday’s $60 breakfast and paid his part. He skipped the $80 dinner and
$40 Sunday brunch. The household changes Meals starting Saturday.

## Expectation

The model expected breakfast to stay settled and Jo to pay Maya $60.

## Rule

A definition applies to every matching expense on its start day. [Named
splits](../../../tabacus-rules-of-engagement.md#named-split-definition)

## Comparison

The Saturday change gives Leo $20 back for breakfast. A one-off dinner and a Sunday
change leave breakfast intact. [Replays](cases.py)

## Limit

A date cannot mark a change between two meals on the same day.

## Takeaway

A date alone cannot express an agreement that begins halfway through a day of shared
meals.
