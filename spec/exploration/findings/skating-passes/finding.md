+++
kind = "coverage"
example = "rink.eli"
control = "rink.flo"
+++

# Bo pays his full $20. Ana can need two payments instead of one.

Sending Bo’s money to Eli makes Ana split her $10 between two people.
A shortcut that directs Bo there passes all 40 accepted stories and
costs the group an extra transfer.

## Story

Flo buys one $10 skating pass for Ana and two for Bo. Dev covers
Cy’s $21 lunch and Eli pays $24 for Cy’s skates. Bo pays first.
Both Eli and Flo can accept his whole $20 without being overpaid.

## Rule

The [fewest-payment plan](../../../design/settlement.md#plans)
sends Ana and Bo to Flo and Cy to Dev and Eli. Nobody’s debt
matches an individual credit. The two pairs of smaller amounts add
up to the larger ones, giving a [unique four-payment finish](notes.md).

## Comparison

The [replays](cases.py) change only whom Bo pays. Everyone then
follows the current suggestions.

| Bo sends $20 to | Ana sends | Cy sends | Transfers | Total |
| --- | --- | --- | ---: | ---: |
| Eli | $6 to Dev, $4 to Eli | $15 to Dev, $30 to Flo | 5 | $75 |
| Flo, as suggested | $10 to Flo | $21 to Dev, $24 to Eli | 4 | $75 |

The [accepted minimum-count example](../../../scenarios/settlement/test_plans.py)
has two exact matches. Pairing the largest debt with the largest
credit finds both. At the rink that shortcut pays Flo from Cy’s $45
first and leaves Bo paying Eli. **Any one of its five payments** rules
out finishing in four.

## Limit

The shortcut was simulated in isolation. The current model passes both
replays. Once Bo pays Eli, four more transfers really are necessary.
