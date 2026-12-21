# What two matching payments can establish

## 2026-12-17 · Research · A transfer intended for both purchases

Before replay an independent agent expected one $120 transfer marked
“lamp and microphone” to cover $60 in each Circle. It was uncertain
how to link the entries to the transfer.

In [`two_accounts.intended_portions`](cases.py) each entry records the
[amount applied to that Circle](../../../design/payments.md#recording).
The two Friday snapshots, histories, IDs, recorders and timestamps match
the duplicated $60 transfer exactly. The bank moved $120 in one story
and $60 in the other.

Recording all $120 at Home instead leaves Maya owing Jo $60 in Home
and Jo owing Maya $60 in Studio. The model has no joint posting action.

## 2026-12-20 · Research · When the bank amounts also match

This time both alternatives have the same two bank transfers on
Friday. Jo and Maya know that Jo’s $120 covered the lamp and the
microphone, $60 each. The second $60 was an advance in just one
Circle. Neither receipt names the purchases.

In `receipts.four_entries` Jo enters $60 in each Circle for the
first transfer. Maya also enters $60 in each. She records the
advance once and repeats Jo’s share of the first transfer in the
other Circle. On Saturday she buys $30 bulbs and a $30 cable for Jo.
The two ledgers now show Jo can collect $30 in each.

| Which of Maya’s entries records the advance? | Home | Studio |
| --- | --- | --- |
| Home · `receipts.extra_at_home` | Jo collects $30 | Jo owes $30 |
| Studio · `receipts.extra_at_studio` | Jo owes $30 | Jo collects $30 |

Both [reconstructions](cases.py) have three $60 entries. They keep
Jo’s two entries and omit Maya’s duplicate. The bank total, payment
dates, senders, recipients and recorders in the original ledgers
all agree with either reconstruction. So does the overall net of
zero after the purchases.

The [duplicate rule](../../../design/payments.md#duplicates) allows
removing either copy **once the duplicate pair is known**. Here each
Circle has a matching pair and just one is a duplicate. Identifying
which depends on what the friends intended for the advance.

## 2026-12-20 · Research · Keeping the two applied amounts distinct

Both receipts cost $60. Jo records $60 at Home. Maya records $40 in
Studio five minutes later. They use the same payment ID, date, sender
and recipient. Switching the two [applied amounts](../../../design/payments.md#recording)
in the rules API moves the $20 debt from Studio to Home.

The [opposite debts case](../../../scenarios/groups/test_opposite_debts.py)
uses separate payment IDs. In four trials I matched payments by ID and
parties across Circles. I tried copying the first amount, copying the
recorder, copying the recording instant or adding the two amounts to
the second entry. Each trial passed all 40 accepted stories.
The four-action example caught the recorder and time at step 14
and the incorrect totals at step 16.

`two_accounts.same_payment_id_is_local` already catches both recording
errors. The [accepted story](../../../scenarios/groups/test_identity.py)
`groups.same_payment_id_in_two_circles` also checks the different amounts
in `two_accounts.unequal_portions`. The friends agree on those amounts
before entry. The model has no bank transaction to allocate.
