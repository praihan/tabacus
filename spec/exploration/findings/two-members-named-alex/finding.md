+++
kind = "coverage"
example = "kit.old_recipient"
control = "kit.corrected_recipient"
+++

# “Pay Alex $60” can mean a different Alex after a correction

Maya’s recipient changes from member 2 to member 6. The research
viewer reports the switch but shows the same instruction before and
after. Paying the first Alex takes a second transfer to settle the group.

## Story

Two members of the workshop are called Alex. Maya enters a $60 kit
under Alex 2, then sees that Alex 6 paid for it. She corrects the
payer. Maya still owes exactly $60.

## Rule

[Group-member IDs](../../../design/rules-of-engagement.md#groups-and-members)
identify the people. Sending money to the original recipient settles
Maya and leaves Alex 2 owing Alex 6 the full amount.

## Comparison

The [two replays](cases.py) check the recipient by ID before and after
the correction. Paying Alex 6 moves $60 once. Paying Alex 2 and then
forwarding the money moves $120 in all.

The [accepted self-payment check](../../../scenarios/payments/test_rejections.py)
would miss a rule that rejected a transfer between people with the same
name. The first replay requires that transfer to succeed.

## Limit

The [display check](notes.md) concerns the research viewer and Casebook
report. It does not establish what a payment app would display or how
Maya chose the recipient.
