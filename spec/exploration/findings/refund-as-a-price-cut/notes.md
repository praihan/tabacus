# How far a price edit can go

## 2026-12-17 · Research · Partial refunds after settlement

Maya and Leo paid $5 and $15, then Maya sent Leo $5. When Maya gets
$15 back, her [balance](../../../design/rules-of-engagement.md#balances-and-settlement-suggestions)
is −$10 net contribution − $2.50 share + $5 sent. She owes Leo $7.50.
Every cent allocation of the remaining $5 instead asks Leo for $2.50
to $7.50. As a control, if Maya paid all $20 and Leo sent her $10,
crediting Maya the revised $5 gives the correct direction and amount.
The public API and Casebook agreed on the control and $0 lower bound.

### Where the edit fails

We ran 8,004,000 histories. Vary Maya’s card payment from $0 to $20
and her refund from 1¢ to $20 in cents. Leo paid the remainder.
Test equal shares and 60/40 with Maya first by ID. Settle before
editing. Compare with Maya paying the whole bill initially. Once
settled, only the share reduction and refund affect her balance.

For each split, 2,001,000 valid net-contribution edits matched the
control. The other 2,001,000 needed a negative contribution and were
rejected without changes. Crediting Leo the whole revised price then
overstated Maya’s balance by exactly the refund above her card payment.

| Result of that second edit compared with the control | Equal | 60/40 |
| --- | ---: | ---: |
| Maya owes less | 999,000 | 798,401 |
| The payment disappears | 2,000 | 1,999 |
| The direction reverses | 1,000,000 | 1,200,599 |
| A payment appears where none was due | 0 | 1 |

In the last row Leo paid everything. Maya’s refund and reduction in
rounded share were both 1¢. The control stayed settled. The edit asked
Leo for 1¢. Both use the same rounding model.

## 2026-12-17 · Research · Correct totals can hide two reversals

Maya paid $100 for a room and Leo $100 for a van. Each received $50
from the other. Leo got the $60 room refund and Maya the $60 van
refund. For the room, Maya spent $50 against a $20 share. Leo owes
her $30. Cutting her original charge to $40 implies she collected
$30 too much. The reverse happens on the van.

Only Circle grouping differs in `returns.together` and `returns.apart`.
A public API control swapped original payers and reversed reimbursements
so each return went to the payer. Price edits then gave both correct
$30 instructions separately and settlement together.
