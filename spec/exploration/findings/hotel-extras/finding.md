+++
kind = "coverage"
example = "hotel.together"
control = "hotel.maya"
+++

# Correcting both card amounts can hide a $40 reimbursement

The hotel charges each card $40 for Maya’s massage. With the
roommates’ original $100 amounts entered as weights, the corrected
bill still shows both settled. Jo has paid for half of Maya’s massage.

## Story

Maya covers $150 and Jo $50 of a $200 room. They agree on $100 each,
with extras charged to whoever used them. Jo pays Maya $50. At checkout
their $280 invoice shows $190 on Maya’s card and $90 on Jo’s.

## Rule

The [correction rule](../../../design/expenses.md#corrections)
requires both contributions and shares to total $280. With
[exact amounts](../../../design/splits.md#methods) of $100 each,
fixing the cards alone would still leave $80 unassigned. The edit
must include revised shares. With equal weights, the same edit
automatically makes both shares $140.

## Comparison

The [accepted parking story](../../../scenarios/expenses/test_charge_corrections.py)
requires revised card amounts and recalculates an equal split.
It cannot catch an implementation that stores fixed amounts as
weights. Such a mistake would get the room right down to the cent.

The [replays](cases.py) keep the same card totals and $50 payment.

| How the $80 enters the ledger | Maya’s total share | Jo’s total share | Still due |
| --- | ---: | ---: | --- |
| Raise the equally split bill to $280 | $140 | $140 | Nothing |
| Separate item for Maya | $180 | $100 | Maya pays Jo $40 |
| Separate item for Jo | $100 | $180 | Jo pays Maya $40 |

No choice of two fixed weights can give the original and revised
personal amounts here. With two people, each unrounded room share
must be within half a cent of $100. Scaling by 1.4 puts both
revised shares within a cent of $140 after rounding.

## Limit

The [model](../../../tabacus_rules/expenses.py) and
[Casebook](../../../casebook/declaration/vocabulary.py) support
one-off weights. The first replay correctly applies them. The
other two represent the invoice in parts. Rejecting a card-only
correction to a bill split by exact amounts remains untested.
