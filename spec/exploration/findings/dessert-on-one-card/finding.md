+++
kind = "coverage"
example = "dinner.change_total"
control = "dinner.separate_dessert"
+++

# Adding Maya’s dessert turns Jo’s $2 credit into a $1 debt

Maya paid for her own $8 dessert. Using the original dollar amounts
as weights assigns $3 of it to Jo when Maya corrects the total.

## Story

Maya ordered $50 of food and Jo ordered $30. Their cards initially
show $48 and $32. Before settling, they find the missing dessert.
The check was $88, with $56 on Maya’s card and $32 on Jo’s.

## Expectation

Before replay, an independent agent expected Maya to add $8 to both
her own share and her card amount. She would still owe Jo $2.

## Rule

For an [exact split](../../../design/rules-of-engagement.md#expense),
the old shares add up to only $80. Saving the $88 correction requires
updated shares. Here the itemized amounts are $58 and $30.

## Comparison

Both [replays](cases.py) keep Jo’s $32 card payment.

| How Maya records the dessert | Maya’s share | Jo’s share | Suggestion |
| --- | ---: | ---: | --- |
| Reprice with weights 50 and 30 | $55 | $33 | Jo pays Maya $1 |
| Add $8 for Maya alone | $58 | $30 | Maya pays Jo $2 |

The [accepted one-off correction](../../../scenarios/expenses/test_charge_corrections.py)
checks that proportional shares scale. An exact split needs a separate
check that rejects outdated shares even when the cards add up.

## Limit

Neither Casebook nor the public API supports exact splits. The second
replay reproduces the intended amounts using two expenses.
