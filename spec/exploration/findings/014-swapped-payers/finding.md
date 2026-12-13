+++
status = "open"
areas = ["expenses", "payments", "settlement"]
+++

# Fixing two swapped payers can send $60 out and straight back

Maya and Jo share two $60 cleaning visits equally. Each paid the cleaner
for one visit. The two entries name the payers the wrong way around.
Neither member owes anything before the corrections or after both are saved.
Maya fixes the first receipt in the morning. Jo fixes the second after lunch.

**Member expectation.** A fresh model anticipated that the first edit would
make Maya look like she had paid for both visits. It would leave the $60
suggestion unpaid until Jo fixed the second receipt. It expected both $60
charges and their equal splits to remain intact.

**Design.** Each saved edit takes effect immediately. A settlement plan
sees the current receipt entries. At the midpoint they say Maya paid both
visits, which would justify collecting $60 if those were the true facts.
[Expense and settlement rules](../../../tabacus-rules-of-engagement.md)

| What the housemates do | Actual money moved between them |
| --- | --- |
| Wait until both payers are correct | $0 |
| Pay the current suggestion after each edit | Jo sends Maya $60, then Maya sends Jo $60 |

**Observed behavior.** Both paths end with the right receipts and zero
balances. Every payment in the second path follows a freshly checked plan.
Reversing the edits reverses the interim suggestion. At $60 and $50 for
the two visits, Jo owes $55 between corrections and $5 after both.
[Four replays](cases.py)

In a separate simulator check, two through six members each paid one $60
bill and the payer names were shifted by one row. Waiting for all fixes
required no transfers. Settling once partway through and again at the end
moved up to $360 in the six-member group. The check tried every nonempty
proper subset before that first settlement, 114 subsets across the five sizes.

**Review question.** When members are correcting several receipts together,
would guidance to finish the corrections before settling be enough? Here
they know the second edit is coming. The ledger has no evidence of that
intent when the first edit is saved.
