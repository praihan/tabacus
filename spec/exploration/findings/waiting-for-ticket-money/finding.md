+++
kind = "coverage"
example = "club.saturday"
control = "club.friday"
+++

# Dev pays for a costume and waits for someone else’s ticket money

Nobody shares both purchases. Even so, the only shortest plan sends
every reimbursement across the two sets of friends. Ana has paid in
full, but Dev waits six days for Flo to pay for her ticket.

## Story

Cy and Dev cover $30 and $40 of Ana’s costume. On Saturday Eli buys
tickets for Bo and Flo at $30 and $40. All six use one theater Circle.
Flo cannot pay until the following Friday.

## Expectation

An independent agent expected Eli to wait for Flo’s $40. It also
identified the possibility of Dev waiting if the club wanted to
minimize payments across outings.

## Rule

[Settlement](../../../design/rules-of-engagement.md#balances-and-settlement-suggestions)
uses the balances of the whole Circle. To finish in three payments,
each buyer must pay one person and each cardholder must receive one
payment. Only Ana can cover Eli’s $70, Bo matches Cy’s $30 and Flo
matches Dev’s $40. Member order plays no role.

## Comparison

The [replays](cases.py) move $140 either way.

| Ana pays | Who waits for Flo | Payments |
| --- | --- | ---: |
| Friday, before tickets | Eli | 4 |
| Saturday, after tickets | Dev | 3 |

The [accepted settlement stories](../../../scenarios/settlement/test_plans.py)
check a tie between shortest plans. Here combining purchases saves
[a transfer](notes.md). In `club.distinct_amounts` all nine balances
differ, yet two costume cardholders wait for Flo’s $110.

## Limit

The delay comes from Flo’s situation. Tabacus records actual transfers
and has no information about availability. The two purchases must be
in the same Circle.
