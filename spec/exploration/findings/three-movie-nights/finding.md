+++
kind = "coverage"
example = "settlement.three_movie_nights"
+++

# Everyone is settled after the third film until Ana records Cy’s $15

After two films Cy owes Ana $15. Cy buys their tickets for a third
film and the ledger shows everyone settled. Once Ana records the
payment Cy sent a week earlier, **Ana owes Cy $15**.

## Story

Ana takes Bo to a comedy. Bo takes Cy to a thriller. Cy takes Ana
to a drama. On each Friday one friend buys both $15 tickets.

Cy follows the suggestion after the thriller and sends Ana $15.
Ana enters the transfer after the drama, using the date it happened.

## Rule

Each member spends $30 and sees two films. With just the three
receipts, every [balance](../../../design/balances.md#calculation)
comes to zero and the [plan](../../../design/settlement.md#plans)
is empty. The [payment](../../../design/payments.md#recording)
credits Cy and debits Ana.

## Comparison

The [accepted chain of debts](../../../scenarios/settlement/test_plans.py)
ends with Cy paying Bo. In the [movie story](cases.py), the ledger
gets a third receipt before anyone records a transfer.

I tried two errors when a new expense produces an empty plan.
Both passed all 40 accepted stories and got all three balances
right here. The check for **no suggestions** caught both.

| If the model falls back to | Who would be asked to send money |
| --- | --- |
| The previous plan | Cy to Ana $15 |
| The outstanding amounts between each pair | Ana to Cy, Bo to Ana and Cy to Bo, $15 each |

The second mistake also passed all 210 earlier research stories.

The last action tests the opposite error. Leaving the list empty
when a payment arrives in a settled Circle passed all 40 accepted
stories. The last check caught the missing $15 from Ana to Cy.

## Limit

The reference model passes. Recording the transfer promptly after
the second film gives the same final $15 payment from Ana to Cy.
The intermediate balances and edit history differ.
