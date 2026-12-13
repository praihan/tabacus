+++
status = "open"
areas = ["expenses", "payments"]
+++

# Listing Jo at $0 changes whether Maya’s delivery fee can be saved

Maya alone pays for a shelf they share equally. Jo enters $40 paid by Maya
and $0 by herself, then sends Maya $20. Both are settled. The receipt turns
up with an $8 delivery fee. Jo changes the charge to $48.

**Member expectation.** A fresh model expected Maya’s contribution to become
$48, Jo’s to stay $0 and Friday’s $20 payment to count. Jo would pay the
remaining $4 separately.

**Design question.** A sole payer covers a revised charge. With multiple
payers the editor must update the exact contributions. The rules leave
open how to count a person explicitly listed as having paid nothing.
[Expense rule](../../../tabacus-rules-of-engagement.md#expense)

| Stored payer contributions | Changing just the $40 total to $48 |
| --- | --- |
| Maya $40 | Accepted. Jo now owes $4. |
| Maya $40, Jo $0 | Rejected. The old $40 charge and settled balances stay in place. |

Updating Maya’s contribution to $48 in the same edit works even with Jo’s
$0 entry. Selecting Maya as sole payer also restores automatic updates.
The rules API independently gave the same results as Casebook. It treats a
two-entry allocation as multiple payers, including an explicit zero.
[Four replays of observed behavior](cases.py)

**Review question.** Should a positive bill with exactly one positive
contributor behave like a sole-payer bill when its total changes? An entry
form could omit unused $0 rows. Existing records can still contain them.
When *all* contributions are zero, there is no positive payer to infer.
The last replay checks that boundary. UI behavior was outside this test.
