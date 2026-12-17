# Research notes for `rounding-per-receipt`

2026-12-13

## Receipt subtotals

A single bill and fully itemized entries can agree even when a subtotal
changes a share. At weights 2 to 1, Jo's share of $14.98 was $4.99 whether
entered once or as $4.99, $4.99 and $5. Grouping the first two charges
made it $5. Grouping the last two kept it $4.99.

The earlier search checked contiguous groupings of 12 lines at those
weights. It used prices modulo three cents since adding three cents raises
the shares by exactly two cents and one cent in every layout. Among 212,941
price patterns with matching endpoints, the largest difference for Jo was
three cents. Revisit if grouping changes a consequential payment.
