+++
kind = "surprise"
example = "classes.wrong_student_pays_extra"
control = "classes.inspect_before_sending"
+++

# Leo can pay Jo’s $20 pottery surcharge while both see a settled balance

Equal fees hide the swapped rosters until a surcharge lands on the wrong student.

## Story

Maya paid $60 each for Jo’s pottery class and Leo’s printmaking class. Their rosters
were reversed. Both reimbursements look fine until pottery adds $20.

## Expectation

An independent agent expected Jo to pay Maya the $20 and Leo to be settled.

## Rule

The saved definition selects the student charged for each class. [Named
splits](../../../tabacus-rules-of-engagement.md#named-split-definition)

## Comparison

If Leo pays the surcharge before the rosters are fixed, Jo must repay Leo $20.
Correcting first lets Jo pay Maya directly. [Replays](cases.py)

At equal prices, swapping the rosters leaves each pupil’s combined
share unchanged. Once the wrong charges are settled, compare each
pupil’s share of the increase under the two rosters. Add up what the
undercharged pupils still owe to get the amount that must move. Here
Jo owes the full $20 and Leo has overpaid by the same $20.

## Limit

Attendance comes from the family. Equal prices hid the original mistake.
