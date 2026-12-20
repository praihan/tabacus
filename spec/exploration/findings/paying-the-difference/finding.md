+++
kind = "surprise"
example = "shelf.difference"
control = "shelf.separate"
+++

# Jo buys Cy a $60 shelf. Why does Cy pay Maya?

Jo and Maya settle two purchases by sending just the difference.
When Cy follows the next suggestion, Home shows everyone settled.
Jo still has to collect $60 from Maya in Studio, a Circle Cy never joined.

## Story

On Friday Maya buys Jo an $80 desk in Home. Jo buys Maya a $60
keyboard in Studio. They agree Jo will send Maya $20 to settle both.
Jo sends it and records it once in Home. On Saturday Jo buys the shelf
entirely for Cy.

## Expectation

An independent agent given just the story expected Cy to pay Jo $60.
It was unsure how to record that Friday’s transfer settled both lists.

## Rule

[Circles settle independently](../../../design/groups.md#membership).
A payment records the [actual direction and applied amount](../../../design/payments.md#recording).
Even applying all $20 to Home leaves Jo owing $60 there. No part of
that transfer went from Maya to Jo to cover Studio.

The shelf brings Jo’s Home balance to zero. Maya is the only person
with a credit there, so Cy’s full $60 goes to her. Jo’s credit in
Studio stays open.

## Comparison

The [replays](cases.py) use the same three purchases.

| Friday’s transfers | Cy follows Home on Saturday | Still to send after Cy pays |
| --- | --- | --- |
| Jo sends the $20 difference | $60 to Maya | Maya sends Jo $60 in Studio |
| Jo sends $80 and Maya sends $60 | $60 to Jo | Nothing |

In `shelf.direct` Cy pays Jo despite the suggestion. After just two
transfers everyone has the money they agreed on. The Circles still
suggest that Jo send Maya $60 and Maya send Jo $60.

## Limit

The offset is an agreement outside Tabacus. The model has no entry
for it. Both transfers in the second row actually happen. Recording
them for a single $20 transfer would misstate who sent money.
