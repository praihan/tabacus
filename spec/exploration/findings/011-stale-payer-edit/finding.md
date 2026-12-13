+++
status = "open"
areas = ["expenses", "groups", "settlement"]
+++

# A payer correction can leave everyone settled with Cy still $20 short

Maya and Bo share a delivery equally. Friday’s entry says Maya paid $80.
Bo reimburses her $40. On Saturday Maya finds the $100 receipt and corrects
the amount. Cy, who actually paid, submits a payer change from Friday’s entry.

**Member expectation.** A fresh model expected both corrections to stand.
Maya should send Cy $90 and Bo should send Cy $10. Bo’s $40 to Maya still
counts. It also allowed Bo to pay Maya the extra $10 and Maya to pay Cy $100.

**Design.** Saved edits take effect in acceptance order. A total-only edit
can keep the current payer. The simulator requires a total when replacing
the payer, even if that is the only fact the member wanted to change. The
rules leave the handling of an outdated editing screen open.
[Dates and corrections](../../../tabacus-rules-of-engagement.md#dates-and-corrections)

| Entries accepted on Saturday | What Cy can collect |
| --- | ---: |
| $100 total, then Cy as payer with the old $80 | $80 from Maya |
| Same two entries, reverse order | $90 from Maya and $10 from Bo |
| $100 total, then Cy as payer with the current $100 | $90 from Maya and $10 from Bo |

**Observed behavior.** Both edits remain in history. In the first row, if
Maya pays the suggested $80, everyone shows settled although Cy spent $100.
Restoring the receipt produces two $10 payments to Cy. If the final receipt
was $60, the same sequence instead leaves Cy returning $10 to each friend.
The replays specify submitted amounts. They do not establish what an editing
screen would submit. [Four cases](cases.py)

**Review question.** Should a payer-only correction carry the current saved
total, or should the editor see that the amount changed before saving? Using
the current total preserves both edits in this case. A member deliberately
correcting both facts still needs a way to submit both.
