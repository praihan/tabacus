# Design principles

Design principles guide tradeoffs across Tabacus. The individual topics
describe how those choices affect members.

## Understandable and predictable shared finances

Tabacus aims to make shared finances understandable and predictable,
even when circumstances change.

A member should be able to explain a change in balance from the group’s
records. When a correction changes a member’s share of an expense, the
[earlier payment retains its amount](payments.md#recording). The
[balance breakdown](balances.md#breakdown) lets the member trace the
difference to the corrected expense.

Predictability can mean two different things when the group settles up.
Keeping a familiar recipient would make an earlier suggestion more stable.
It would also allow two groups with identical balances and member IDs to
get different suggestions because of their payment histories.

Tabacus gives the same suggestion for the same balances and member IDs.
Its [tie-breaking rule](settlement.md#ties) preserves that guarantee even
when a partial payment [changes another member’s suggested recipient](settlement.md#recipients).
