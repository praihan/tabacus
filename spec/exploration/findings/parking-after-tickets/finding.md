+++
kind = "coverage"
example = "payments.credit_covers_parking"
control = "payments.debt_carries_into_parking"
+++

# Jo’s extra $10 covers parking even though Lee paid for it

Maya buys Jo a $40 ticket. If Jo gives her $50, Maya owes Lee $20
after parking. If Jo gives her $30, Jo owes Lee the whole $20.
Clearing the old balances would ask them each for $10.

## Story

On Thursday Jo hands Maya cash for the ticket. On Friday Lee pays
$30 for parking, shared equally among the three. Nobody settles
the $10 difference before Lee adds the new bill.

## Rule

The [balance calculation](../../../design/balances.md#calculation)
includes every recorded payment. A $10 credit offsets the next
$10 share even when someone else pays the merchant.

## Comparison

The [accepted rent payments](../../../scenarios/payments/test_amounts.py)
check a partial payment and return an overpayment. Neither adds
another expense while the difference is outstanding.

In the [two stories](cases.py), only the cash amount changes.
I simulated starting a new bill with the balances cleared after
the previous payment. All 40 accepted stories passed. Both stories
caught a $10 debt for a friend who should be settled. Clearing only
after overpayments or only after partial payments tripped the
corresponding story alone.

## Limit

Both replays pass on the reference model. Jo and Maya count all
the cash toward their Circle, including the extra $10.
