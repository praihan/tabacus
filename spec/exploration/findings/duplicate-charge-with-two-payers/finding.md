+++
kind = "coverage"
example = "cards.keep_one_whole_charge"
control = "cards.keep_both_contributions"
+++

# Keeping just one copy of a $90 dinner can cost Jo $20

Two of the three diners entered the same meal. Zeroing Jo’s copy
without moving her $20 contribution to the other bill makes her owe
$30 instead of $10.

## Story

Maya pays $70 and Jo $20. They share the meal equally with Leo.
Each payer records the entire $90 as their own contribution.

## Expectation

An independent agent would check both slips and credit both payers on a single
expense.

## Rule

Each [expense](../../../design/rules-of-engagement.md#expense) counts
separately and can credit multiple contributors.

## Comparison

The [replays](cases.py) zero the second charge. Crediting both slips
on the first leaves Jo owing $10. Leo owes $30 either way.

A [late copy](notes.md) can restore the unpaid dinner’s suggestions
after Jo and Leo have each sent Maya $30. With both slips on file
Maya should return $20 to Jo. Adding the old bill under a fresh ID
instead asks Jo for $10 and Leo for $30 again.

## Limit

Zeroing a charge keeps its history. The stories assume one meal.
Two genuine purchases can have identical amounts and dates.
