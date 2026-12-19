# Design principles

Design principles guide tradeoffs across Tabacus.
The individual topics describe how those choices affect members.

## Understandable and predictable shared finances

Tabacus aims to make shared finances understandable and predictable, even when circumstances change.

A member should be able to explain a change in [balance](balances.md) from the group’s [ledger](ledger.md).
When a correction changes a member’s [share of an expense](expenses.md), an earlier payment retains its [applied amount](payments.md#recording).
The [balance breakdown](balances.md#breakdown) lets the member trace the difference to the corrected expense.

Predictability can mean two different things when the group settles up.
Keeping a familiar recipient would make a [suggested payment](settlement.md) more stable.
It would also allow two groups with identical balances and [group-member IDs](groups.md#identity) to get different settlement plans because of their payment histories.

Tabacus gives the same settlement plan for the same balances and group-member IDs.
Its [tie-breaking rule](settlement.md#ties) preserves that guarantee even when a [partial payment](payments.md#amounts) changes [another member’s suggested recipient](settlement.md#recipients).
