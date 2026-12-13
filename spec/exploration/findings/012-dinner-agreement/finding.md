+++
status = "open"
priority = "routine"
areas = ["splits", "payments"]
+++

# A dinner agreement can reopen a breakfast everyone paid for

Three housemates share a $60 Saturday breakfast. Maya pays, and Jo and
Leo each reimburse her $20. Leo then starts night shifts. From dinner
onward Maya and Jo agree to split their meals without him. Maya pays
$80 for Saturday dinner and $40 for Sunday brunch.

**Member expectation.** A fresh model expected breakfast and both payments
to stay settled. Jo would pay Maya $60 for dinner and brunch. Leo would
owe nothing and have nothing to collect.

**Design.** A definition of the same named split effective on Saturday
applies from the start of Saturday, regardless of when members enter it.
Members can select a one-off split or a different named split on an expense.
[Dates and corrections](../../../tabacus-rules-of-engagement.md#dates-and-corrections)

| How they record the two-person agreement | Result after brunch |
| --- | --- |
| Change Meals effective Saturday | Leo can collect $20 for the breakfast he ate. Jo is asked to pay Maya $50 and Leo $20. |
| Change Meals effective Sunday | Leo owes $26.66 for the dinner he missed. |
| Start Sunday and make Saturday dinner a two-person one-off | Breakfast stays settled. Jo owes Maya $60. |
| Create a second named split effective Saturday and use it from dinner | Same $60 result. Breakfast keeps the original Meals agreement. |

**Recommendation.** Keep the transition-day example for routine coverage.
One one-off dinner lets the household keep the Meals name going forward.
A second named split also works if they want to keep both agreements
available. The replays verify shares, actual breakfast payments and final
suggestions through Sunday. [Four cases](cases.py)
