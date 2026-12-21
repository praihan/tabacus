+++
kind = "coverage"
example = "payments.sixty_for_the_court"
+++

# Jo’s $60 leaves Lee owing $20 to each friend

Maya has $80 to collect from two players. Jo gives her $60,
including $20 beyond Jo’s own debt. Giving Lee credit for the extra cash
would cost Jo $20.

## Story

Maya pays $120 to hire a squash court for three friends.
Jo and Lee each owe her $40. Jo offers to advance another $20
until Lee can pay. Maya records one cash payment from Jo.

## Rule

The [payment](../../../design/payments.md#recording) credits its
sender. It takes Jo from $40 in debt to $20 in credit and reduces
Maya’s credit to $20. Lee’s [debt](../../../design/balances.md#calculation)
stays at $40.

## Comparison

In the [accepted rent example](../../../scenarios/payments/test_amounts.py)
there is only one person expected to pay. All 40 accepted stories
passed both simulated errors below. Both kept the right $60 record.

| When several people owe Maya | Who Lee would be asked to pay |
| --- | --- |
| Count only the amount suggested for Jo | Maya $40 |
| Apply the remainder to the next sender when Maya still has money to collect | Maya $20 |

The [court story](cases.py) checks balances and both suggested
payments. If Jo handed over just $40, both shortcuts would
correctly leave Lee owing Maya $40.

## Limit

The reference model passes. Jo supplies all $60 from her own
wallet and the friends count all of it toward the Circle.
