# Design principles

These principles guide decisions and tradeoffs across Tabacus.
Departures should have a compelling justification.

When principles conflict, explain the compromise alongside the decision.

## Simplicity

Tabacus should accommodate many ways of sharing expenses through a small set of familiar concepts.

### Prefer composition over specialization

Favor existing mechanisms, even when uncommon arrangements require a little extra effort.

Consider introducing a new mechanism when members would otherwise have to misrepresent what happened, keep separate records or repeatedly perform substantial manual work.

> [!example]- Accounting for a favor
> Maya agrees to cover a larger share of dinner because Jo drove her home last week.
>
> They can record the amounts they agreed to pay.
> Tabacus need not understand the nature or value of the favor.

### Specialize interactions before specializing behavior

Adapt interactions to the circumstances while keeping the underlying financial model consistent.

A couple may benefit from a simpler [expense form](expenses.md#expense-form) than a group of twelve.
Both should be able to reason about expenses in the same way.

### Make product decisions on behalf of members

Prefer a consistent product decision over another setting.

Give members a choice when it reflects a meaningful agreement or accommodates a substantially different need.
Would they have reason to make this choice outside Tabacus?

> [!example]- Dividing rent
> Roommates decide how to divide their rent.
> Tabacus decides how to distribute any remaining cents after rounding.

### Keep optional complexity local

Members should be able to adopt sophisticated features without requiring everyone else to understand them.

Be particularly selective about introducing concepts that affect how other members interpret their own finances.

> [!example]- Scanning a receipt
> An organizer uses a receipt scanner to assign individual items to participants.
> Everyone else can understand the resulting expense through ordinary contributions and shares.

## Explainability

Members should be able to understand their finances without specialist knowledge of accounting or algorithms.

### Make individual balances independently verifiable

Members should be able to calculate their own [balances](balances.md) from the information Tabacus provides, down to the last cent.

Be reluctant to sacrifice this ability for convenience.

### Make complex calculations understandable through their consequences

A calculation can be difficult to perform and still produce an outcome that is easy to understand.

Accept computational complexity where it delivers a meaningful benefit and members can understand the result.

> [!example]- Settling up
> Members should be able to understand how the [suggested payments](settlement.md#plans) settle the group’s balances.
> They need not work through every step Tabacus took to choose those payments.

### Preserve the information needed to investigate changes

Give priority to helping members understand what they owe or can collect today.

Where practical, retain enough information for curious members to reconstruct earlier balances and investigate [what changed](ledger.md#history).

> [!example]- A balance reopens after settlement
> Maya pays $100 for a cabin she shares equally with Jo.
> Jo reimburses Maya $50.
> The host subsequently refunds Maya $20.
>
> Jo’s revised share is $40, and her recorded payment is $50.
> She now has $10 to collect.
>
> The [balance breakdown](balances.md#breakdown) establishes what Jo is owed.
> The expense history explains why that changed.

### Make explanations easy to share

Members should be able to explain financial outcomes to people who don’t use Tabacus.

Favor explanations that travel well through conversation, messages and screenshots.

### Let members choose how deeply to investigate

Keep everyday interactions focused on what members need to know.

Make supporting calculations, explanations and history easy to find without requiring everyone to work through them.

## Predictability

### Keep financial outcomes independent of entry order

Members should be free to rearrange expenses without changing what anyone owes simply because the entries appear in a different order.

Give dates financial significance only where they reflect a meaningful agreement, such as which [named split definition](splits.md#dates) applies to an expense.

Avoid rules that require members to undo subsequent transactions before correcting an earlier entry.
Preserve the [applied amounts](payments.md#recording) of recorded payments, including debt forgiveness.

> [!example]- Moving an expense
> Maya moves a dinner expense from Friday to Saturday.
> Maya and Jo’s agreement is the same on both days, so everyone’s balance stays the same.
>
> If a different agreement applies on Saturday, the shares change accordingly.
> Previously recorded payments still count.

### Keep settlement suggestions predictable

Tabacus gives the same [settlement plan](settlement.md#recipients) for the same balances and [group-member IDs](groups.md#identity).
Recording a payment [exactly as suggested](settlement.md#stability) leaves every other suggestion unchanged.

## Scalability

A [Circle](groups.md#rules-for-circles) should remain practical to use as its ledger grows over many years.

If supporting unusually large changes would make the rules or their implementation substantially more complex, prefer a simple limit.
Set limits high enough that members are unlikely to reach them in ordinary use.
Choose limits that Tabacus can check cheaply before performing the calculations they constrain.

### Bound the reach of recalculations

Prefer rules that let Tabacus calculate each expense independently.
When a change can affect several expenses, set a clear limit on how far its effects can spread, including through a chain of dependent expenses.
The amount of history Tabacus must revisit for a single change should be independent of the Circle’s age.

Wherever possible, preserve members’ ability to [correct individual entries](ledger.md#edits) no matter how long ago they were recorded.
