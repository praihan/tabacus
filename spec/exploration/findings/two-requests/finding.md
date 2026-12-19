+++
kind = "surprise"
example = "teams.both_requests"
control = "teams.rechecked"
+++

# Ana owes $100 to the same two people. Their requests add up to $199.98.

A penny correction on someone else's order swaps the amounts Ana
should send to Dev and Flo. Both ask her for $99.99. Each request
matches the list when they checked it.

## Story

Ana, Bo and Cy order $100, $100.02 and $99.98 of jerseys for three
teams in the same Circle. Dev and Flo put $99.99 and $200.01 on
their cards. Cy also orders $250.02 of equipment. Eli and Gus
correct who covered a penny of that bill, from Eli to Gus.

Dev asks Ana for his money before that correction. Flo checks
afterward. Neither knows what the other requested.

## Expectation

An independent agent given the purchases expected Ana to pay Dev
$99.99 and Flo 1¢ throughout. It also flagged the risk of paying
almost twice if the list changed, and was unsure who would repay her.

## Rule

[Settlement](../../../design/rules-of-engagement.md#balances-and-settlement-suggestions)
considers the whole Circle. Bo’s $100.02 exactly matches Eli’s
credit before the edit. Breaking that match changes the shortest
plans. The tie-break now gives Ana a penny payment to Dev.

| Ana's list | Dev | Flo | Total |
| --- | ---: | ---: | ---: |
| Before | $99.99 | $0.01 | $100 |
| After | $0.01 | $99.99 | $100 |

## Comparison

Both [replays](cases.py) take six transfers. Paying both requests
leaves Ana collecting $99.98 from Cy and moves $650. Rechecking Dev's
request sends him just a penny from Ana and $99.98 from Cy. The total
falls to $550.02.

In the [rental replays](notes.md) all six pairs stay fixed after a
$100 deposit correction. Ana uses an earlier list and the others use
the last. Every buyer pays the right total, yet Eli must forward $100
to Gus. Paying three separate requests for $100.01 each instead leaves
Ana collecting $200 from Bo.

## Limit

Requests happen outside Tabacus. Buyers act before seeing each other’s
payments and intend the full amounts to count. Checking the sum of
requests catches an overpayment but cannot tell which list others used.
