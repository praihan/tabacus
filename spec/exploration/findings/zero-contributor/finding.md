+++
kind = "ambiguity"
example = "shelf.zero_row_blocks_total_only"
control = "shelf.single_contribution_auto_updates"
+++

# Listing Jo at $0 blocks a correction from $40 to $48

Maya covered the whole shelf. Whether Jo appears on the receipt at
$0 determines whether Maya can add delivery by editing just the total.

## Story

Jo reimbursed Maya $20 for half of a $40 shelf. Maya adds $8 for
delivery. The original receipt lists Jo contributing $0 to the merchant.

## Expectation

An independent agent expected Maya’s contribution to rise to $48
and Jo to owe $4.

## Rule

A [sole payer’s contribution](../../../design/rules-of-engagement.md#expense)
follows the total. The rule leaves open whether a $0 row counts
as another payer.

## Comparison

In the [replays](cases.py), listing Jo blocks a price-only edit.
Omitting Jo’s row lets it through and Jo owes $4. Explicitly updating
contributions also works.

The block can prevent a mistake when [restoring a zeroed receipt](notes.md).
Maya and Jo each paid $40. Leaving only Maya on the $0 entry and
restoring just the $80 total makes Jo appear to owe another $40.

## Limit

The public API agrees with the replays. No form behavior was tested.
