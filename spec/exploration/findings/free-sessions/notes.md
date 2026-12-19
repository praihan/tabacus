# What can be checked without moving a definition

## 2026-12-17 · Research · Testing eligibility without a move

The public API accepted both free sessions with December 1 terms.
A December 2 start caused a separate `RuleViolation` per session
naming the bill, split and date. In an isolated run we substituted a
one-off split among payers when lookup failed for a $0 bill. Only
`studio.named` failed, at the first expected rejection.

The [model](../../../tabacus_rules/groups.py) and [Casebook actions](../../../casebook/declaration/actions.py)
can replace weights. Adding later terms leaves earlier coverage intact.
