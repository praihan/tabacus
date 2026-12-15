+++
areas = ["expenses", "payments", "settlement"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "groceries.return_the_advance", event = 4, member_id = 3 }
control = { story_id = "groceries.carry_the_advance", event = 3, member_id = 3 }
+++

# Returning Leo’s $10 grocery advance makes him pay again

Leo sends Maya $40 toward a $30 grocery share. Jo then finds the missing slip,
bringing the shared groceries to $120.

## Expectation

With the advance kept, the model expected Maya to pay Jo $20 and Leo to owe nothing.

## Rule

Every actual transfer survives a correction to the total.
[Payments](../../../tabacus-rules-of-engagement.md#payment)

## Comparison

Returning $10 early means Leo and Maya must each send Jo $10. Keeping the advance
lets Maya pay Jo $20 alone. [Replays](cases.py)

## Limit

The intent to carry credit forward comes from the household.

## Takeaway

Returning the credit before all receipts are in creates another trip through the bank
for Leo.
