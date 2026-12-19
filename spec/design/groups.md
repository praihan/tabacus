---
scope: Circles, Trips, membership and identity
---
# Groups and members

A **group** is the unit of accounting in Tabacus.
Each group has its own [ledger](ledger.md), [member balances](balances.md) and [settlement plan](settlement.md).

## Rules for Circles and Trips

### Membership

A **member** is a person with a [group-member ID](#identity) and a [balance](balances.md) in the group.

| Group | Membership |
| --- | --- |
| **Circle** | An ongoing group that starts with its founding members and an empty ledger. Membership is fixed at creation. A couple can form a two-person Circle. |
| **Trip** | A temporary group that members may join as it unfolds. Someone without an account can participate as an NPC. |

An **NPC** is a Trip member without a linked account.
Like any other member, an NPC can be a [payer](expenses.md#recording), a [participant in a split](splits.md) or the sender or recipient of a [payment](payments.md).

Every [expense](expenses.md) and payment belongs to exactly one group.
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

Each member receives a **group-member ID** on joining a Circle or Trip.
It uniquely identifies that member within the group and stays the same throughout their membership.
An NPC receives an ID when the spot is created.
Claiming the spot through an invitation preserves the ID and all expenses, payments and balances associated with it.

**Member order** is ascending group-member ID.
It resolves ties in [rounding](splits.md#rounding) and in the [comparison of settlement plans](settlement.md#ties).

## Ending a Trip

### Rules for ended Trips

Any Trip member with a linked account may mark the Trip as ended.
Members with linked accounts retain access to their balances and may still [record payments](payments.md#recording), enter late bills and [make corrections](ledger.md#edits).

Ending a Trip leaves its balances intact.
A member is [settled](balances.md#calculation) whenever their balance in the Trip is zero.

### Active Trips

An ended Trip leaves the active Trips list.
