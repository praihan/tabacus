+++
areas = ["splits", "expenses", "payments"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "classes.wrong_student_pays_extra", event = 10, member_id = 3 }
control = { story_id = "classes.inspect_before_sending", event = 9, member_id = 3 }
+++

# Leo can pay Jo’s $20 pottery surcharge while both see a settled balance

Maya paid $60 each for Jo’s pottery class and Leo’s printmaking class. Their rosters
were reversed. Both reimbursements look fine until pottery adds $20.

## Expectation

The model expected Jo to pay Maya the $20 and Leo to be settled.

## Rule

The saved definition selects the student charged for each class. [Named
splits](../../../tabacus-rules-of-engagement.md#named-split-definition)

## Comparison

If Leo pays the surcharge before the rosters are fixed, Jo must repay Leo $20.
Correcting first lets Jo pay Maya directly. [Replays](cases.py)

## Limit

Attendance comes from the family. Equal prices hid the original mistake.

## Takeaway

Equal fees hide the swapped rosters until a surcharge lands on the wrong student.
