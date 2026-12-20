+++
kind = "coverage"
example = "van.jo_card"
control = "van.maya_card"
+++

# Assuming Maya paid the fuel fee could send $40 the wrong way

Maya was the only payer on the first entry for a rental van.
Jo adds her own card and settles her share. When an $80 fuel fee
arrives, charging it automatically to Maya would ask Jo for $40
even if she should get $40 back.

## Story

Lee records a $400 rental for Maya and Jo. He credits Maya with
the whole bill. Jo corrects the receipt to $250 from Maya and $150
from Jo. They split equally, so Jo sends Maya $50.

Lee gets the new $480 total before he knows which card was charged.

## Rule

A [price correction](../../../design/expenses.md#corrections)
uses the current payers. With two cards on file, Lee’s change to
the total alone fails. The earlier $50 payment stands. Once he has
both amounts, the new share is $240 each.

## Comparison

Only the final card allocation differs in the [first two replays](cases.py).

| Card charged for fuel | Maya paid | Jo paid | Jo after her $50 transfer |
| --- | ---: | ---: | --- |
| Jo’s | $250 | $230 | Collects $40 |
| Maya’s | $330 | $150 | Owes $40 |

In `van.one_card` the correction goes the other way. Two payers
become one. Jo sends Maya $200 for the original rental. Updating
the total alone succeeds and Jo owes another $40.

The [accepted examples](../../../scenarios/expenses/test_charge_corrections.py)
start with one payer or several. All 40 accepted stories and 185
earlier research stories passed three mistakes simulated separately
in memory. None tried a total alone after changing between one and
several payers. The new stories catch each mistake at step 11.

| Mistake | Effect |
| --- | --- |
| Assign the increase to the original sole payer | Jo owes $40 even when the fee went to Jo’s card |
| Give the original sole payer the entire revised charge | Jo’s $150 contribution disappears and she owes $190 |
| Still require a breakdown after the correction to one payer | Lee cannot save the $480 total alone |

## Limit

The current model passes all three replays. The fuel fee updates
the same rental receipt. A separately billed purchase could have
its own payer.
