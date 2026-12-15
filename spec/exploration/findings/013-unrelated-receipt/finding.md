+++
areas = ["expenses", "settlement"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "rental.one_cent_redirects_nonparticipant", event = 3, member_id = 1 }
control = { story_id = "rental.lower_pass_redirects_one_cent", event = 3, member_id = 1 }
+++

# One cent on someone else’s receipt can redirect a whole payment

Ana owes Cy $100 for her pass. A separate rental shifts one cent of its contribution
from Cy to Dev. Ana had no part in the rental.

## Expectation

The model kept Ana paying Cy and added a penny transfer. It also allowed pooling.

## Rule

The planner considers all balances together and minimizes the number of transfers.
[Settlement](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

## Comparison

The penny redirects Ana’s entire $100 to Dev. At a $99.98 pass price only a penny
changes destination. [Replays](cases.py) · [Notes](notes.md)

## Limit

The group can still use other routes. The correction changes who pays whom without
changing Ana’s debt.

## Takeaway

Ana’s balance stays fixed while a correction to a purchase she never shared redirects
her payment.
