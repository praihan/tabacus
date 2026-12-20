+++
kind = "coverage"
example = "tickets.cy_before_dinner"
control = "tickets.dev_before_dinner"
+++

# Ana pays Cy the same $10 twice on the shortest route

Ana’s first $10 payment counts. A late dinner for two other friends
puts the same instruction back on her list. Every way to finish in
three more payments now requires Ana to send Cy another $10.

## Story

Ana and Bo owe $60 and $40 for tickets. Cy advanced $20, Dev $50
and Eli $30. Ana’s list says to pay Cy $10 and Dev $50.
Between Ana’s payments, Eli records a $20 dinner shared with Dev.

## Expectation

For the original ticket story, an independent agent expected Ana’s
$10 payment to leave her paying Dev $50, with Bo paying Cy $10 and
Eli $30. The agent allowed other routes. That is exactly the list
until dinner goes in.

## Rule

A full [suggested payment](../../../design/settlement.md#plans)
can leave both members unsettled. Ana still owes $50 and Cy can
collect $10. Dinner changes neither balance. Now Dev and Eli each
need $40.

To finish in three payments, each recipient must get just one.
Bo’s $40 covers either Dev or Eli. Ana must pay the other $40
and send Cy another $10.

## Comparison

The [ticket replays](cases.py) change which full suggestion Ana
pays first. She sends $60 in total either way.

| Ana first pays | What happens after dinner | Total moved by the group |
| --- | --- | ---: |
| Cy $10 | Ana sends Cy another $10 and Dev $40. Bo pays Eli $40. | $100 in four payments |
| Dev $50 | Ana and Dev each pay Cy $10. Bo pays Eli $40. | $110 in four payments |

The [accepted order case](../../../scenarios/settlement/test_payment_order.py)
covers a recipient who settles. All 40 accepted stories missed a
[simulated mistake](notes.md) that hid suggestions matching an earlier
payment. It hides the second $10 here.

| Replay | Why a paid instruction returns |
| --- | --- |
| `seats.ten` | Bo pays Eli $10 of $20. A tie sends Ana to Cy for another $10. At $9.99 she still pays Dev. |
| `seats.three_times` | Two partial payments by Cy bring Ana’s $10 payment to Dev back twice. All three payments count. |
| `finale.forty` | After two installments, Bo must pay Dev $10 again to finish in four. One cent less from Cy leaves five payments. |

In `drink.taking_turns`, Ana records $10 to Cy and immediately gets
the same instruction again. It happens twice. Bo has already paid Dev
and Eli. He [records one payment](notes.md) during each of Ana’s
first two transfers. In `drink.wait` Ana checks after both entries
and sends Cy $30 once. The group moves $55 either way.

## Limit

Ana pays one instruction before the dinner entry and checks again
afterward. With no other changes, recording any full suggestion
preserves the rest of the list. With fixed bills, an
[immediate repeat after one installment](notes.md) requires a tie.
A second installment can force the repeat.
