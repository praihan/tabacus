# Sender and contributor in a joint account

## 2026-12-17 · Research · Who can receive credit?

Before reimbursement Jo owes $90, Sam owes $30 and Maya can collect
$120. The public API gave these results for every possible single
sender. Two entries of $60 with distinct IDs leave Jo owing Sam $30.

| Sender | Outcome |
| --- | --- |
| Jo | Sam owes Jo $30 |
| Sam | Jo owes Sam $90 |
| Maya | Rejected as a payment to herself |

The [payment record](../../../tabacus_rules/payments.py) has one
sender, as does the [Casebook declaration](../../../casebook/declaration/vocabulary.py).
Changing the recorder does not change who receives credit for
sending money. The result assumes neither deposit in the shared
account was itself a payment from one roommate to another.

## 2026-12-17 · Research · When Maya helps fund the transfer

If Maya supplied $60, recording $120 received but reducing her credit
by only $60 would require another $60 sent. That would record at
least $180 of transfers. The [self-payment rule](../../../scenarios/payments/test_rejections.py)
prevents Maya recording her own half as money sent to herself.

Across all 12,001 allocations from $0 to $120 in cents, we credited
Jo’s positive contribution and tried Maya’s remainder. All 12,000
positive self-payments failed. Sam always owed $30.

| Jo contributed | Sam pays |
| --- | --- |
| $0 through $90 | Maya alone |
| $90.01 through $119.99 | Jo the amount above $90, Maya the rest |
| $120 | Jo alone |

Only the last of the 12,001 allocations makes the full receipt agree
with the contribution treatment. This assumes both deposits remain
individually attributable until the withdrawal.
