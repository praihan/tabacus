# Research notes for `incompatible-payment-instructions`

2026-12-13

## Why even checking every pair can miss an extra transfer

For k $10 pastry orders, give Ana a cake costing (k + 2) × $10. Dev and
Eli each advance (k + 1) × $10. With Ana first and Dev before Eli, Ana
must pay both and the tie-break gives her the smallest possible first
payment to Dev, $10. Every pastry buyer is directed to Dev.

Ana pays k × $10 to Eli. She now owes $20 and Eli is due $10. As long as
one pastry buyer is free to pay Eli, every debtor can finish in a single
payment. Once every pastry buyer pays Dev, Ana has to send $10 to each
shopper. Every proper subset works and the full set costs one extra.

The original sweep checked all 508 subsets for two through eight pastries.
The [replays](cases.py) cover two and three. The [pair search](../../experiments/joint_bank_choice.py)
looks for this interaction outside the bakery example.
