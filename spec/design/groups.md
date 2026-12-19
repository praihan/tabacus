---
scope: Circles, Trips, membership, identity and participation
---
# Groups and members

A **group** is the unit of accounting in Tabacus and settles its balances independently of other groups.
Each group has its own [ledger](ledger.md), [member balances](balances.md) and [settlement plan](settlement.md).

## Rules for Circles and Trips

### Membership

A **member** is a person with a stable [group-member ID](#identity) and a [balance](balances.md) in the group.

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

A group-member ID uniquely identifies a member within one group and stays the same throughout their membership.
Each member receives this ID on joining a Circle or Trip.
An NPC receives an ID when the spot is created.
Claiming the spot through an invitation preserves the ID and all expenses, payments and balances associated with it.

Member order ranks members from lowest to highest group-member ID.
It resolves ties in [rounding](splits.md#rounding) and in the [comparison of settlement plans](settlement.md#ties).

## Participation

> [!abstract] Expected usage
> Members generally know and trust one another, maintain the [ledger](ledger.md) in good faith and resolve disagreements informally.
>
> | Members | Typical groups | Expected frequency |
> | --- | --- | --- |
> | 2 | Couples, close friends | Very common |
> | 3–5 | Roommates, small trips | Very common |
> | 6–10 | Group vacations | Common |
> | 11–20 | Larger vacations and events | Occasional |
> | 21+ | Clubs and large events | Rare |
>
> A minority of members typically maintain the ledger.
> Other members may occasionally consult their [balances](balances.md) or rely entirely on information shared outside Tabacus.
>
> Trips may include substantial numbers of [NPCs](#membership).
> A 12-person Trip might have six members with linked accounts, only two of whom regularly maintain the ledger.
> NPCs routinely pay for [expenses](expenses.md), share receipts and make [transfers](payments.md).

### Design priorities

Tabacus should accommodate groups of up to 20 members comfortably.
Larger groups fall outside the primary audience.

A Trip should remain practical to manage even when most members have no linked account.
For example, two members should be able to maintain the ledger and coordinate settlement for a 12-person Trip with ten NPCs.

Design decisions should favor cooperation between trusted members.
Preventing intentional dishonesty is a secondary consideration.

## Ending a Trip

### Rules for ended Trips

Any Trip member with a linked account may mark the Trip as ended.
Members with linked accounts retain access to their balances and may still [record payments](payments.md#recording), enter late expenses and [make corrections](ledger.md#edits).

Ending a Trip leaves its balances intact.
A member is [settled](balances.md#calculation) whenever their balance in the Trip is zero.

### Active Trips

An ended Trip leaves the active Trips list.
