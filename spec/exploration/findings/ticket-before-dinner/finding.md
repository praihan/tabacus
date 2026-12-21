+++
kind = "coverage"
example = "concert.after_dinner"
control = "concert.before_dinner"
+++

# Counting only $60 of Jo’s $100 would make her pay for Maya’s dinner

Maya has $60 to collect when she records Jo’s $100 transfer. Counting
all $100 leaves them owing Leo $40 each. Capping it at $60 leaves Jo
owing Leo the whole $80.

## Story

Maya buys Jo a $100 concert ticket on Thursday. Jo pays the suggested
$100 straight away. Leo covers an $80 Friday dinner for Jo and Maya.
He records the bill that evening. Maya records Jo’s transfer on
Saturday morning.

## Rule

The [payment](../../../design/payments.md#recording) counts for
the full amount the friends applied to their Circle. By Saturday
Jo owes $140 on the ledger. The $100 exceeds Maya’s $60 credit
but leaves Jo with [money still to pay](../../../design/payments.md#amounts).
Maya now owes her share of dinner.

## Comparison

In the [control](cases.py) Maya enters the payment on Thursday.
Both routes finish with Jo sending $140, Maya sending $40 and Leo
receiving $80. The three payments total $180.

The [accepted rent cases](../../../scenarios/payments/test_amounts.py)
have one person to pay. All 40 accepted stories passed two isolated
tests. The Thursday control passed both. The Saturday replay caught
each mistake.

| Mistake | First wrong balance on Saturday |
| --- | --- |
| Cap a partial payment at the recipient’s positive credit | Step 12, Jo owes $80. |
| Apply the excess to Jo’s next suggestion | Step 13, Maya is settled. The ledger shows $40 paid to Leo. He received nothing. |

None of the 142 earlier research stories caught the cap. Four caught
the change of recipient.

Two [more replays](cases.py) start with the same bills.
Jo waits until Saturday to pay and sends everything to Maya.
Leo still has $80 to collect in both.

| Story | Jo sends Maya | Jo’s balance | What Maya owes |
| --- | ---: | --- | --- |
| `concert.one_transfer` | $140 | Settled | $80 to Leo |
| `concert.ten_extra` | $150 | Can collect $10 | $80 to Leo and $10 to Jo |

[Crediting both suggested recipients](notes.md) would hide Leo’s
entire $80 even with the right amount and recipient in history.

## Limit

The model counts the full $100 for Maya in both $100 replays. The errors
were simulated. The timing changes the list available to the recorder.
The friends never change how much of the transfer counts.
