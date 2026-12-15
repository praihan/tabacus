+++
priority = "routine"
areas = ["expenses", "splits", "payments"]
kind = "surprise"
expectation_source = "independent"
example = "museum.protected_fares_nia_owes"
control = "museum.free_cancellation_direct"
+++

# A visitor who drops out can collect $30 or owe another $10

Jo, Leo and Nia advance Maya $30 each. Nia drops out and the two remaining museum
tickets rise to $50 apiece.

## Expectation

Separate predictions honored free cancellation or Nia’s promise to cover the price
increase.

## Rule

Updating the cost keeps all three actual transfers. The chosen split assigns the new
shares. [Expenses](../../../tabacus-rules-of-engagement.md#expense)

## Comparison

If Nia covers the $40 increase she owes $10 more. With free cancellation she collects
$30. [Replays](cases.py)

## Limit

The original $90 was a quote. There was one purchase and no merchant refund.

## Takeaway

The price change alone cannot establish whether Nia promised to protect the others’
fares.
