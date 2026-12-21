+++
kind = "surprise"
example = "two_accounts.return_undoes_second_payment"
control = "two_accounts.confirm_before_recording"
+++

# Returning Saturday’s $60 leaves Maya short even though both Circles show settled

Jo pays for two purchases. Counting Friday’s transfer in both Circles
makes Saturday’s payment look like an overpayment.

## Story

Maya buys Jo a $60 lamp in Home and a $60 microphone in Studio. They each record
Friday’s one transfer in a different Circle. Jo pays for the microphone on Saturday.

## Expectation

An independent agent would remove the duplicate and record Saturday’s payment
once.

## Rule

Each [Circle](../../../design/groups.md#membership)
keeps an independent history. Payment IDs apply within a Circle.

## Comparison

In the [replays](cases.py), recording Friday only in Home leaves
Studio settled on Saturday. Counting Friday twice and returning
Saturday’s $60 produces the same two zero balances but leaves Maya
with only $60 for $120 of purchases.

The [same Friday records](notes.md) can correctly represent two
halves of one $120 transfer. Only the external evidence differs.

Even the bank totals can leave the duplicate uncertain. In
`receipts.four_entries`, Jo sends $120 and $60. The Circles count
$240. [Two ways to account for the same $180](notes.md) reverse
both $30 suggestions.

In `two_accounts.unequal_portions` the friends assign $60 of one
$100 transfer to Home and $40 to Studio. They reuse the same payment
ID. Home settles and Jo owes Maya $20 in Studio. Copying Home’s
amount would hide that $20. Counting the full $100 in Studio would
leave Jo with $40 to collect there.

## Limit

The model cannot move or delete a payment. Maya’s return is a new
transfer. The ledger cannot check it against the bank statement.
