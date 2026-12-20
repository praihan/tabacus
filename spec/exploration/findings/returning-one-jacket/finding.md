+++
kind = "surprise"
example = "jackets.together"
control = "jackets.apart"
+++

# Jo returns her $150 jacket and owes $75 for Maya’s

Maya passes the entire $150 refund to Jo. Their equal split still
charges Jo for half the jacket Maya kept. Taking Jo off the shared
agreement also cancels her $150 share of groceries.

## Story

Maya buys $300 of groceries and two $150 jackets on Saturday. The
housemates share groceries equally and each covers her own jacket.
Both bills come out even, so they use the same Household split.
Jo sends Maya $300. On Sunday Jo returns her jacket. The store
refunds Maya’s card and Maya sends Jo $150.

## Expectation

Before replay I expected the full $150 to settle Jo’s jacket. That
would leave her paying just $150 for groceries.

## Rule

The [remaining cost](../../../design/expenses.md#corrections)
of the jacket purchase is $150. The equal split assigns $75 to
each person. Both bills use Household on the same day, so no
[effective date](../../../design/splits.md#dates) can change the
terms for just the jackets.

## Comparison

The [four replays](cases.py) keep both transfers totaling $450.

| How the costs are divided | Jo’s groceries | Jo’s jacket share | Jo after receiving $150 |
| --- | ---: | ---: | --- |
| Keep both purchases equal | $150 | $75 | Owes $75 |
| Ring up each jacket separately for its owner | $150 | $0 | Settled |
| Remove Jo from Household | $0 | $0 | Collects $150 |
| Give Maya two shares and Jo one in Household | $100 | $50 | Settled |

The last row gets the total right by moving $50 between purchases.
If Maya then returns **her own** jacket, Jo has $50 to collect.
With separate purchases she stays settled.

## Limit

The model has no [refund entry](../../../design/expenses.md#refunds).
Reducing the charge here gives the same net contribution and cost
because Maya paid everything and received every refund. It loses
the original charge and refund as separate facts. The control uses
separate purchases from the outset. Changing only one existing
bill to a one-off split is outside the model.
