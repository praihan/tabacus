+++
kind = "coverage"
example = "printing.jobs"
control = "printing.invoice"
+++

# Grouping one invoice by print job changes all three recipients

The $168.12 invoice gives Ana, Bo and Cy the same payment instructions
whether entered as one expense or five separate lines. Grouping those
lines by job changes every recipient. Grouping by service changes
them all again.

## Story

Three classes order 6, 7 and 8 bundles. They use that ratio for every
expense. The same five people cover the same amounts in all four
[replays](cases.py).

## Rule

[Each expense rounds independently](../../../design/rules-of-engagement.md#expense).
A penny can change which buyer exactly matches a card balance. Three
payments suffice only when each buyer pays that matching card.

## Comparison

| Expenses entered | Ana pays | Bo pays | Cy pays |
| --- | --- | --- | --- |
| Whole invoice or five lines | Gus $48.03 | Hal $48.04 | Ivy $48.05 |
| Three jobs | Hal $48.04 | Ivy $48.05 | Gus $48.03 |
| Three services | Ivy $48.05 | Gus $48.03 | Hal $48.04 |

All 40 accepted stories missed [carrying rounding across expenses](notes.md)
with the same unequal weights. The subtotal and line replays catch it.

For two $4.99 purchases an independent agent expected the extra cent
to alternate, leaving both housemates settled. Instead the lower ID
gets it twice. Maya owes Jo a penny. Reversing their IDs reverses the
debt. One $9.98 receipt or two $5 entries leave both settled.

## Limit

The members can choose the grouping. The print order requires three
distinct credits a cent apart. No rounding ties occur on that order.
