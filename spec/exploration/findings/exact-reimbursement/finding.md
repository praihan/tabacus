+++
kind = "coverage"
example = "boots.two_recipients"
control = "boots.direct"
+++

# Ana owes exactly what Fran paid for her boots. Neither pays the other.

Ana sends $30 and $70 to the two people who bought supplies. Fran
collects $40 and $60 from the people who used them. Reimbursing Fran
directly would take the same four payments across the group.

## Story

Fran covers a $100 pair of boots for Ana. Later, Dev records a separate
$100 supply order in the same hiking Circle. Dev and Eli paid $30 and
$70. Bo and Cy used $40 and $60 of supplies.

## Expectation

An independent agent expected Ana to pay Fran $100, Bo to pay Dev $30
and Eli $10, and Cy to pay Eli $60. It was less sure of the recipients
because the Circle could settle both purchases together.

## Rule

[Settlement](../../../design/rules-of-engagement.md#balances-and-settlement-suggestions)
breaks ties between shortest plans by comparing the sorted transfers.
Ana has the lowest sender ID. Dev’s ID is lower than Fran’s, so Ana
paying Dev comes before Ana paying Fran.

## Comparison

In [`boots.two_recipients`](cases.py) Ana stops paying Fran once
supplies are entered. Giving Fran the lowest cardholder ID at creation
produces the predicted plan. Both [matching exact amounts first and
comparing IDs as text](notes.md) fail the first replay while passing
all 40 accepted stories, including the [tie-break checks](../../../scenarios/settlement/test_plans.py).

The equipment replays keep IDs fixed. Hal covered $70 for Ana and Ivy
$80 for Bo. At $80.01 or $79.99 for supplies every shortest plan pays
both back directly. At $80 only one of eight shortest plans skips both
matches. Tabacus picks that one, changing all six pairs.

## Limit

The model follows the written tie-break. [Six people are needed](notes.md)
to skip a unique match and nine to skip two. Members cannot reorder
themselves in an existing Circle.
