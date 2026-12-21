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

In `tickets.two_recipients`, both friends pay for Lee’s tickets.
Lee sends $90 to Alex with ID 3 first. Counting it for ID 2 would
tell Lee to pay ID 3 again. Using a name to find the recorder alone
would leave the balances right but credit the wrong Alex with
[recording the receipt](../../../design/ledger.md#history).

In `tickets.cardholder_correction`, Lee and one Alex each cover a
$90 ticket for Lee. Lee sends the other Alex $90 by mistake.
[Correcting the contributions](../../../design/expenses.md#corrections)
leaves the recipient, Alex with ID 2, owing $90 to the actual
cardholder, Alex with ID 3. The original transfer stands and Lee
is settled. A comparison by payer name and amount would ignore
the correction because both slips still say Lee $90 and Alex $90.

## Limit

The model passes all four replays. The mistakes were simulated. The
stories establish the effect of choosing a specific member ID. They
cannot show how Lee would tell the two friends apart in the app.
