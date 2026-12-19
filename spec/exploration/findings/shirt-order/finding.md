+++
kind = "coverage"
example = "shirts.flo_first"
control = "shirts.cy_first"
+++

# A rounding error can send all six buyers to the wrong people

A tied cent on a $280.04 order determines where all six buyers
send their money. Three floating-point calculations each break that
tie incorrectly in one replay and pass all 40 accepted stories.

## Story

Six club members order 1, 2, 3, 4, 8 and 10 shirts respectively. Gus,
Hal and Ivy cover $50.01, $110.01 and $120.02 on three cards. Ana buys
one shirt. She owes exactly $10 after rounding in both examples.

## Rule

After [rounding down](../../../design/rules-of-engagement.md#expense)
there are two cents left. Dev wins the first with a remainder of 4/7
of a cent. Cy and Flo have 3/7 each despite ordering three and ten
shirts. The lower member ID wins.

Each buyer can settle in one payment. The [fewest-payment rule](../../../design/rules-of-engagement.md#balances-and-settlement-suggestions)
then forces every recipient. There is no second tie to break.

## Comparison

The [replays](cases.py) change only Flo’s ID at Circle creation. Each
column shows the buyers reimbursing each volunteer.

| Card | Flo comes before Cy | Cy comes before Flo |
| --- | --- | --- |
| Gus · $50.01 | Ana and Dev | Bo and Cy |
| Hal · $110.01 | Cy and Eli | Ana and Flo |
| Ivy · $120.02 | Bo and Flo | Dev and Eli |

The [accepted rounding stories](../../../scenarios/expenses/test_rounding.py)
test equal weights in a tie and unequal weights with different
remainders. Even a **$10 fee split 4:1:1** exposes the missing case.
The three-person replay catches all three [simulated errors](notes.md).

The [photo replays](notes.md) reproduce the switch without a tie.
One of 56,001 photos moves from Cy to Flo. All percentages still look
the same. Dev and Eli alone follow the old instructions. Everyone sends
the right amount, yet Ivy collects twice her $120.02 advance. Forwarding
raises the total to $400.06 across eight payments.

## Limit

The current model uses integer remainders and passes all five
replays. The calculation errors were simulated. The photo example
assumes the buyers act before seeing each other’s payments.
