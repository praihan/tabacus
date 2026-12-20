+++
kind = "coverage"
example = "tickets.both"
control = "tickets.advance"
+++

# Lee received both $90 payments. Does Alex still owe Alex?

Two friends called Alex each send Lee $90. Crediting the first Alex
twice would leave the other owing another $90. Treating a payment
between them as a self-payment would block a real reimbursement.

## Story

Lee buys two $90 theater tickets, one for each Alex. Two $90 deposits
arrive on Saturday. The morning one comes from Alex with ID 2. Lee
records both and knows who sent each one.

## Rule

[Member IDs](../../../design/groups.md#identity) distinguish the
friends. A [payment](../../../design/payments.md#recording) needs
two distinct members. They can have the same display name.

## Comparison

The [two replays](cases.py) change the sender of the afternoon deposit.

| Who sent it | After Lee receives $180 | Total transferred to settle |
| --- | --- | ---: |
| Alex with ID 3 | Everyone is settled. | $180 |
| Alex with ID 2 | Alex with ID 3 owes Alex with ID 2 $90. | $270 |

The [accepted duplicate check](../../../scenarios/payments/test_recording.py)
has one sender paying twice. The [self-payment check](../../../scenarios/payments/test_rejections.py)
has one member on both sides.

All 40 accepted stories and 136 earlier research stories passed two
isolated tests. Picking the lowest ID with the sender’s name credited
ID 2 with $180. Step 12 of `tickets.both` caught that error. Rejecting
payments between identical names blocked the final $90 in
`tickets.advance` at step 17.

## Limit

The model passes both replays. The mistakes were simulated. The
stories establish the effect of the sender’s ID once chosen. They
cannot show how Lee would tell the two friends apart in the app.
