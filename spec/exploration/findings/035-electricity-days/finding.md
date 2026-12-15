+++
areas = ["splits", "expenses", "payments"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "electricity.count_resident_days", event = 4, member_id = 2 }
control = { story_id = "electricity.divide_each_day", event = 4, member_id = 2 }
+++

# Counting days can turn Jo’s $10 electricity credit into a $10 debt

Jo advances $70 and moves out after November 15. Maya pays a $240 bill dated December
1 for all of November. Every day costs the same and its residents split the day.

## Expectation

The model put Jo’s share at $60 and expected $10 back.

## Rule

One date selects the named split for the whole bill. A one-off split can express a
different calculation. [Dates and
corrections](../../../tabacus-rules-of-engagement.md#dates-and-corrections)

## Comparison

Counting resident days 30 to 15 makes Jo owe $10. Counting half-day shares 45 to 15
gives Jo $10 back. Using December’s terms returns $70. [Replays](cases.py)

## Limit

The service period and equal daily cost come from the story.

## Takeaway

Counting resident days gives shared days twice the weight of solo days. Splitting
each day’s cost reverses who owes $10.
