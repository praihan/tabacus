---
scope: Circles, Trips, membership and identity
---
# Groups and members

A **group** is the unit of accounting in Tabacus.
Each group has its own [ledger](ledger.md), [member balances](balances.md) and [settlement plan](settlement.md).

## Rules for Circles and Trips

### Membership

| Group | Membership |
| --- | --- |
| **Circle** | An ongoing group that starts with its founding members and an empty ledger. Membership is fixed at creation. A couple can form a two-person Circle. |
| **Trip** | A temporary group that members may join as it unfolds. Someone without an account can participate as an **NPC**. |

Every expense and payment belongs to exactly one group.
Groups settle independently, even when they have identical membership.
These rules use one currency throughout.

> [!example]- Opposite debts in two groups
> Jo owes Maya $30 in *Camping*.
> Maya owes Jo $20 in *Household*.
> Jo’s $30 payment to Maya settles *Camping*.
> Jo still has $20 to collect in *Household*.
>
> See the [accepted stories about opposite debts](../scenarios/groups/test_opposite_debts.py).

### Identity

Each member receives a stable **group-member ID** on joining a Circle or Trip.
An NPC receives an ID when the spot is created.
Claiming the spot through an invitation preserves the ID and all expenses, payments and balances associated with it.

**Member order** is ascending group-member ID.
It resolves ties in [rounding](splits.md#rounding) and in the [comparison of settlement plans](settlement.md#ties).

## Ending a Trip

### Rules for ended Trips

Any member may mark a Trip **ended**.
Members retain access to their balances and may still [record payments](payments.md), enter late bills and [make corrections](ledger.md#edits).

Ending a Trip leaves its balances intact.
A member is [settled](balances.md#calculation) whenever their balance in the Trip is zero.

### Active Trips

An ended Trip leaves the active Trips list.
