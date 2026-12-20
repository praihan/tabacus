+++
kind = "ambiguity"
example = "groceries.old_book"
control = "groceries.before_pass"
+++

# Was Jo’s $100 a full payment, a $40 overpayment or a partial payment?

All three descriptions fit the same transfer, depending on which
balance Jo compares it with. Jo followed the full suggestion when
she paid. By the time Maya records it, Jo still owes $40.

## Story

On Thursday at noon Maya enters $200 of groceries shared equally.
Jo sends the suggested $100 at 13:00. At 14:00 she remembers the
$40 book she bought for Maya on Wednesday and records it with
Wednesday’s date. On Saturday Maya buys Jo an $80 rail pass before
recording Thursday’s transfer.

## Rule

The [amounts rule](../../../design/payments.md#amounts) compares
the applied amount with the sender’s debt “immediately before the
payment.” The [transfer](../../../design/payments.md#recording)
has a calendar date. Its [ledger entry](../../../design/ledger.md#history)
also has a recording instant.

| Which balance Jo uses | Jo owed | How $100 compares |
| --- | ---: | --- |
| The ledger when she sent the money | $100 | Paid in full |
| The bills [dated through Thursday](../../../design/ledger.md#dates), including Wednesday’s book | $60 | Paid $40 extra |
| The ledger just before Maya recorded the transfer | $140 | Paid part, leaving $40 |

## Comparison

In the [first comparison](cases.py) the only change is when Maya
records the $100. Enter it after the book on Thursday and Jo has
$40 to collect. Enter it after the pass on Saturday and she owes
$40. The final position on Saturday is the same either way.

In `groceries.thursday`, `groceries.friday` and `groceries.saturday`
Jo buys and enters the book on Friday. Recording Thursday’s transfer
on the day settles Jo. Recording it on Friday gives her $40 to collect.
Recording it on Saturday leaves her owing $40.

### Does knowing Jo followed a current suggestion help?

In `groceries.leo_card`, Leo puts the $80 pass on his card and
records it at 14:00 on Thursday. Maya enters Jo’s $100 at 16:00.

| When Jo could have sent the money | What the list said | How much of her debt she paid |
| --- | --- | --- |
| 13:00 | Maya $100 | All $100 |
| 15:00 | Maya $100 and Leo $80 | $100 of $180 |

Both times fit the same three history entries. Even knowing that
Jo followed an entire suggestion fails to distinguish them.

In `groceries.maya_card`, Leo enters the same pass on Maya’s card.
The later list says to pay Maya $180. Now only the earlier list
fits that account of the transfer.

## Limit

The [current balance](../../../design/balances.md#calculation) is
unambiguous. The model supplies no payment classification.

Only the story supplies the 13:00 send time. Had Jo sent the same
$100 at 15:00 on Thursday, after entering Wednesday’s book, the
entire recorded history in `groceries.old_book` could be identical.
The suggestion at the time of sending would have been $60.
