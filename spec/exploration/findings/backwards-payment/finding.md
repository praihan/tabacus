+++
kind = "coverage"
example = "desk.try_again"
control = "desk.once"
+++

# Recording an $80 payment backwards and then forwards still leaves $80 due

Jo pays once. A reversed entry doubles her apparent debt to $160.
Recording the real transfer brings it back to $80.

## Story

Maya buys an $80 desk for Jo. Jo sends her $80 once. Maya enters
the transfer with herself as sender. Jo tries to record the actual
transfer using first the same payment ID and then a new one.

## Expectation

An independent agent expected Jo to correct the original entry or
cancel it and record the real transfer once. Nobody should send
more money.

## Rule

The [payment rule](../../../design/payments.md#recording)
calls for the actual parties. The [correction rules](../../../design/ledger.md#deletions)
allow members to delete a mistaken entry and keep its history.
In the reference model a payment ID identifies one transfer in
that Circle, even if the next attempt swaps the parties.

## Comparison

In [`desk.try_again`](cases.py), reusing the ID fails and leaves $160
due. A new ID records two opposing transfers totaling $160. They cancel
in the balances, leaving the desk unpaid. `desk.once` settles both.

The [accepted retry](../../../scenarios/payments/test_recording.py)
repeats the same parties. All 40 accepted stories pass if the
[duplicate check](notes.md) also requires the sender and recipient
to match. The backwards entry exposes that gap.

The ID also matters for two genuine transfers. In
`desk.two_installments` Jo pays $30 on Saturday and $50 on Sunday.
Using Saturday’s ID again fails even though the amount, date and
recorder changed. With a fresh ID the two payments settle the desk.

After both payments, a retry of Saturday’s first entry still fails.
Checking only the most recent payment would count $110 for the desk
and tell Maya to send Jo $30 back.

## Limit

The model supports adding payments only. The control starts with the
correct entry. It cannot demonstrate a deletion or its history.
