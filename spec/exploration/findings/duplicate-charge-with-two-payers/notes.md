# One dinner, two expense IDs

## 2026-12-17 · Research · Same receipt, different reference

After both $30 reimbursements an independent agent expected Maya to
return $20 to Jo, keep both payments, discard the duplicate and leave
Leo settled.

In [`receipt.old_reference`](cases.py) the original expense ID is
rejected. A fresh ID credits Maya $60 and debits Jo and Leo $30 each,
exactly offsetting both reimbursements. In `receipt.three_cards` all
three paid $30 at dinner. The fresh copy hides **two** $30 refunds.

### Three isolated duplicate checks

The [Circle](../../../tabacus_rules/groups.py) keeps separate expense
and payment IDs. All 40 accepted stories missed these changes.

| Mistake | First evidence |
| --- | --- |
| Match expense ID and payer allocation | `receipt.old_reference` step 19 accepts the old single payer after correction. All 168 earlier replays passed. |
| Require different payment and expense IDs | All three receipt stories reject Jo’s payment at step 3. |
| Match date, amount and split alone | Both fresh IDs fail, as do the second bills in the four earlier dinner stories. |

The [accepted retry](../../../scenarios/payments/test_recording.py)
covers payments. The [two-Circle case](../../../scenarios/groups/test_opposite_debts.py)
reuses an expense ID in another Circle.
