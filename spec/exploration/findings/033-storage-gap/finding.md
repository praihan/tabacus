+++
areas = ["splits", "expenses", "payments"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "storage.check_start_after_payment", event = 8, member_id = 1 }
control = { story_id = "storage.check_start_before_invoice", event = 7, member_id = 1 }
+++

# A late storage bill asks Maya for $120 after she moves out

Maya leaves storage on November 15. Jo’s solo agreement is saved from November 30.
Both earlier receipts look right until a late $240 bill dated November 15 arrives.

## Expectation

The model assigned the whole bill to Jo and left Maya’s earlier $60 payment intact.

## Rule

The bill date selects the agreement even when a receipt arrives late. [Dates and
corrections](../../../tabacus-rules-of-engagement.md#dates-and-corrections)

## Comparison

Using the saved start asks Maya for $120. If she pays, Jo returns it after the date
is fixed. Correcting first avoids both transfers. [Replays](cases.py)

## Limit

The move date is supplied by the members. The earlier receipts alone cannot establish
it.

## Takeaway

A gap between the move and the saved start date only becomes visible when a late bill
lands in it.
