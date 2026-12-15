+++
areas = ["payments", "settlement"]
kind = "ambiguity"
expectation_source = "independent"
example = { story_id = "payments.bank_confirmation_entered_again", event = 4, member_id = 2 }
control = { story_id = "payments.record_only_when_received", event = 2, member_id = 2 }
+++

# Next Saturday’s bank transfer clears Jo’s balance today

Jo schedules $80 for a shelf on December 19. On December 12 she records it with the
later date while she can still cancel.

## Expectation

The model expected $80 outstanding until the transfer cleared.

## Rule

The rule describes recording money when it changes hands. Validation of a future
transfer date is unspecified.
[Payments](../../../tabacus-rules-of-engagement.md#payment)

## Comparison

The early entry settles Jo immediately. Recording confirmation under a new ID makes
Maya owe $80. Waiting for receipt settles the bill once. [Replays](cases.py)

## Limit

A real local transfer in UTC+13 can be dated a day later than its UTC recording
instant.

## Takeaway

An early entry and a later confirmation can count the same transfer twice. A UTC date
check can also flag genuine payments.
