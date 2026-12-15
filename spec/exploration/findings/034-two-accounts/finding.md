+++
areas = ["groups", "payments", "settlement"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "two_accounts.return_undoes_second_payment", group_key = "studio", event = 3, member_id = 1 }
control = { story_id = "two_accounts.confirm_before_recording", group_key = "studio", event = 2, member_id = 1 }
+++

# Returning Saturday’s $60 leaves Maya short even though both Circles show settled

Maya buys Jo a $60 lamp in Home and a $60 microphone in Studio. They each record
Friday’s one transfer in a different Circle. Jo pays for the microphone on Saturday.

## Expectation

The model would remove the duplicate and record Saturday’s payment once.

## Rule

The Circles have separate histories. A transfer in one cannot validate an entry in
the other. [Groups and
members](../../../tabacus-rules-of-engagement.md#groups-and-members)

## Comparison

Counting Friday twice makes Saturday’s real payment look like a $60 overpayment.
Recording Friday only in Home leaves Studio settled on Saturday. [Replays](cases.py)

## Limit

The bank statement is external. The runner has no deletion action.

## Takeaway

Both ledgers can look settled after a mistaken refund leaves Maya $60 short. The bank
statement exposes the duplicate.
