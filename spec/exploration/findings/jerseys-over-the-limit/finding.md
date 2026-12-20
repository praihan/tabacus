+++
kind = "surprise"
example = "league.split"
control = "league.switch"
+++

# No suggested pair fits a six-transfer finish under a $500 limit

The shortest list has five payments. Splitting the two over $500
takes seven. The coaches can settle in six, but only if every one
of them pays different people.

## Story

Four coaches order 14, 16, 6 and 7 jerseys at $50 each. Eli, Flo,
Gus and Hal put $700, $800, $250 and $400 on their cards. The coaches
use a service that allows up to $500 per transfer.

## Rule

The [settlement rule](../../../design/settlement.md#plans)
minimizes payments with no upper limit. To finish in five, Ana must
pay Eli $700 and Bo must pay Flo $800. The other two coaches can
settle with Gus and Hal in three payments.

## Comparison

In both [replays](cases.py), the coaches transfer $2,150 and record
each payment immediately. They check again after each transfer.

| Coach | Ana starts with $500 to Eli | Ana starts with $450 to Flo |
| --- | --- | --- |
| Ana | Eli $500 and $200 | Flo $450 and Gus $250 |
| Bo | Flo $500 and $300 | Eli $400 and Hal $400 |
| Cy | Gus $250 and Hal $50 | Eli $300 |
| Dev | Hal $350 | Flo $350 |

Ana’s $450 is absent from the initial list. The five suggestions
after that payment all fit.

In a [second order](notes.md#when-sending-less-first-saves-a-payment),
all six suggestions exceed $500. Sending the most allowed and
checking again always takes thirteen transfers. Ana sending $200
first instead of $500 lets the coaches finish in twelve.

## Limit

The $500 maximum is hypothetical and applies separately to each
transfer. The [six-payment solution](notes.md) uses none of the
pairs available in any five-payment plan. Changing the tie-break
alone cannot produce it.
