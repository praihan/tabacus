+++
kind = "surprise"
example = "two_accounts.return_undoes_second_payment"
control = "two_accounts.confirm_before_recording"
+++

# Returning Saturday’s $60 leaves Maya short even though both Circles show settled

Both ledgers can look settled after a mistaken refund leaves Maya $60 short. The bank
statement exposes the duplicate.

## Story

Maya buys Jo a $60 lamp in Home and a $60 microphone in Studio. They each record
Friday’s one transfer in a different Circle. Jo pays for the microphone on Saturday.

## Expectation

An independent agent would remove the duplicate and record Saturday’s payment
once.

## Rule

The Circles have separate histories. A transfer in one cannot validate an entry in
the other. [Groups and
members](../../../tabacus-rules-of-engagement.md#groups-and-members)

## Comparison

Counting Friday twice makes Saturday’s real payment look like a $60 overpayment.
Recording Friday only in Home leaves Studio settled on Saturday. [Replays](cases.py)

## Limit

The bank statement is external. Neither the rules API nor Casebook can
delete a payment or move it between Circles. Maya’s return transfer adds
a new payment and leaves Friday’s duplicate in place.
