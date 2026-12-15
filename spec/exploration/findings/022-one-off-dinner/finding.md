+++
areas = ["expenses", "splits", "payments"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "dinner.one_off_zero_then_settle", event = 7, member_id = 2 }
control = { story_id = "dinner.one_off_replacement_together", event = 5, member_id = 2 }
+++

# Replacing one dinner can move $105 to correct a $30 share

Maya paid $90 for a one-off dinner. Jo and Leo each reimbursed $30. They then realize
Jo was absent.

## Expectation

The model expected Jo to recover $30 and the two attendees to bear $45 each.

## Rule

The runner can change the amount or a named split. A direct one-off roster edit is
unavailable. [Dates and
corrections](../../../tabacus-rules-of-engagement.md#dates-and-corrections)

## Comparison

Zeroing the charge, settling and adding a replacement moves $105. Waiting for both
changes moves $30. [Replays](cases.py)

## Limit

These are two saves. Neither path demonstrates how a direct roster edit would behave.

## Takeaway

The two-save workaround exposes an intermediate balance. A direct change to the guest
list remains untested.
