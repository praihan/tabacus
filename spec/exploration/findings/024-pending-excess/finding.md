+++
areas = ["payments", "expenses", "settlement"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "rail.act_on_conditional_transfers_before_bank", event = 5, member_id = 2 }
control = { story_id = "rail.two_cross_payments_after_confirmation", event = 4, member_id = 2 }
+++

# Two $40 payments depend on Bo’s $100 clearing

Bo schedules $100 to Cy for a ticket corrected to $60. Dev separately bought Ana a
$40 ticket.

## Expectation

In the $100 Ana variant, the model expected Cy to wait for the money before returning
the excess.

## Rule

The ledger counts actual payments. A scheduled bank transfer has no pending state.
[Payments](../../../tabacus-rules-of-engagement.md#payment)

## Comparison

If Bo’s payment clears, Ana pays Bo and Cy pays Dev $40 each. If they do that early
and the bank cancels, Bo owes Cy $100. [Replays](cases.py) · [Notes](notes.md)

## Limit

Bank cancellation and early action are external assumptions.

## Takeaway

Both cross-payments rely on the bank transfer clearing. Sending them early can leave
Bo owing the full $100.
