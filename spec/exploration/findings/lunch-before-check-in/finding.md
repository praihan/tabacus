+++
kind = "coverage"
example = "payments.lunch_after_check_in"
control = "payments.lee_stays_longer"
+++

# Jo’s $30 lunch payment counts even after the rental leaves her settled

When Maya records the $30 she received, Jo has a zero balance.
Jo now has $30 to collect. Reversing that payment to fit the
current balances would leave Jo owing $30.

## Story

Maya pays $90 for lunch. Jo and Lee each send Maya the suggested
$30. Before Maya records the transfers, Lee enters their $240 weekend
rental. Jo paid $110 and Lee $130. They split the flat rate by nights
stayed. Maya and Jo each stay one night.

## Rule

[Payments](../../../design/payments.md#recording) use the actual
sender, recipient and amount. Even when the
[plan has changed](../../../design/settlement.md#late-expenses-and-corrections),
Jo’s transfer adds $30 to her [balance](../../../design/balances.md#calculation)
and subtracts $30 from Maya’s.

## Comparison

The [two stories](cases.py) vary only Lee’s stay. Jo’s $30 goes
on record first. Lee’s $30 follows.

| Lee stays | Before Jo’s entry | After both entries |
| --- | --- | --- |
| One night | Jo is settled and Maya owes Lee $20. | Maya owes Jo $30 and Lee $50. |
| Two nights | Maya is settled and Lee owes Jo $20. | Maya owes Jo $50 and Lee $10. |

The [accepted change of recipient](../../../scenarios/settlement/test_plans.py)
has a debtor paying someone settled. I tried inferring direction from
the other person’s balance whenever one party was settled. All 40
accepted stories passed. Both rental stories caught the reversed $30
at Jo’s entry. Each also checks the second transfer and the remaining
payments in full.

## Limit

The friends’ transfers at lunch are a premise. The ledger records
the payment date and the time Maya enters each payment. It cannot
confirm the time money moved.
