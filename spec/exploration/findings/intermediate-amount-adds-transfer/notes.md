# Research notes for `intermediate-amount-adds-transfer`

## 2026-12-16 · Research · Why only $10 and $30 work

After Bo’s installment, Ana owes $40 and Bo owes $20. Cy and Dev are
each due $30. Two transfers cannot settle those balances because neither
debt matches a claim. The [replays](cases.py) show that three suffice.

Suppose Ana pays Cy less than $30. Everyone still has a balance, so
finishing in two more payments requires each buyer to pay one recipient
in full. Bo’s $20 can only match Cy’s remainder, which means Ana must
have sent $10. Paying the full $30 also works because only Dev is left
to collect. A check of every cent from $0.01 through $30 found exactly
those two amounts. The other 2,998 choices took four transfers.

More generally, draw a line for each transfer in a shortest direct plan.
A cycle would let us alternately add and subtract the same amount until
one transfer vanished. So removing any line splits its connected group
in two. The transfer must equal the net debt on one side. When all
balances are multiples of $10, every such transfer is too. The $20 case
shows why that condition alone is insufficient.
