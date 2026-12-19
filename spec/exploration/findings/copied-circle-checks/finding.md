+++
kind = "coverage"
example = "paint.copied"
control = "paint.local"
+++

# The viewer marks $40 in both directions as passed for a single payment

Jo pays Maya once. A copied Casebook check displays $40 from Maya to
Jo alongside the correct $40 from Jo to Maya. Both checks read the
same transfer. The labels come from different Circles.

## Story

At Home, Maya is member 1 and Jo is member 2. Maya owes Jo $40 for a
lamp. In Studio their IDs are reversed. Jo owes Maya $40 for paint.
The story author reuses Home’s references for two checks in Studio.

## Rule

[Member IDs](../../../design/rules-of-engagement.md#groups-and-members)
belong to a group. [Casebook references](../../../casebook/declaration/vocabulary.py)
compare by ID in the selected Circle. Checking member 1 in Studio
therefore checks Jo, even when the reference is labelled Maya.

## Comparison

Both [replays](cases.py) check Studio’s suggested payment by ID,
one transfer from Jo, none from Maya and unchanged Home balances.
Only `paint.local` uses Studio references throughout. That fixes
the [labels](notes.md) without changing a single recorded action.

The [accepted two-Circle stories](../../../scenarios/groups/test_opposite_debts.py)
use the same ID for each person in both Circles. A check that looked up
labels in the wrong Circle would go unnoticed there.

## Limit

This requires an author to reuse references across different ID
assignments. The discrepancy is in the viewer’s check text. The recorded
payment, receipt title and settlement plan all identify the right people.
