+++
areas = ["expenses", "payments"]
kind = "ambiguity"
expectation_source = "independent"
example = { story_id = "shelf.zero_row_blocks_total_only", event = 3, member_id = 2 }
control = { story_id = "shelf.single_contribution_auto_updates", event = 3, member_id = 2 }
+++

# Listing Jo at $0 blocks a correction from $40 to $48

Jo has paid Maya $20 for half of a $40 shelf. Maya adds $8 for delivery. The original
receipt lists Jo contributing $0 to the merchant.

## Expectation

The model expected Maya’s contribution to rise to $48 and Jo to owe $4.

## Rule

A sole payer’s contribution follows the total. The wording leaves room for
disagreement about a zero row.
[Expenses](../../../tabacus-rules-of-engagement.md#expense)

## Comparison

Listing Jo at $0 blocks a total-only edit. Omitting that row lets it through and Jo
owes $4. Updating the contribution explicitly also works. [Replays](cases.py)

## Limit

The public rules API agrees with the replay. No form behavior was tested.

## Takeaway

The result depends on whether a payer is counted by having an entry or by
contributing a positive amount.
