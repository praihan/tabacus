---
scope: Circles, Trips, membership, identity, account links, invitations and participation
---
# Groups and members

A **group** is a set of people who track shared expenses and payments in one [ledger](ledger.md).
Each group has its own [member balances](balances.md) and [settlement plan](settlement.md).

## Membership

An **account** identifies a person using Tabacus.
A **member** represents a person within a particular group.

Each member has a [balance](balances.md) in the group and may [contribute to expenses](expenses.md#payers-and-contributions), [participate in splits](splits.md#participants) and make or receive [payments](payments.md).

Tabacus supports two kinds of groups, both of which [settle independently](#group-independence).

| Group | Purpose |
| --- | --- |
| **Circle** | An ongoing group with fixed membership, such as a couple or a household. |
| **Trip** | A temporary group whose membership can change as the Trip unfolds. |

A **spot** is a member’s place in a Trip, whether or not the member has a linked account.

### Members without linked accounts

An **NPC** is a Trip member without a linked account.

NPCs participate in the group’s finances in the same way as other members.
Members with linked accounts can [record expenses and payments](ledger.md#who-can-change-the-ledger) on their behalf.

An NPC can link an account later by [claiming their spot](#claiming-and-unclaiming-a-spot).

> [!example]- A friend joins halfway through a Trip
> Maya adds Jo as an NPC and records Jo’s share of a cabin.
> Jo pays for groceries and sends Maya the receipt.
> Maya records the expense with Jo as the payer.
>
> When Jo claims her spot, both expenses already appear in her balance.

## Rules for groups

### Group independence

Every [expense](expenses.md) and [payment](payments.md) belongs to exactly one group.
Groups settle independently, even when they have identical membership.
These rules use one currency throughout.

> [!example]- Opposite debts in two groups
> Jo owes Maya $30 in *Camping*.
> Maya owes Jo $20 in *Household*.
> Jo’s $30 payment to Maya settles *Camping*.
> Jo still has $20 to collect in *Household*.

### Identity

A group-member ID uniquely identifies a member within one group.

Each member receives an ID when their membership is created and keeps it throughout that membership.
The group never reuses an ID, even after the member is removed.

Member order ranks members from lowest to highest group-member ID.
It resolves ties when [rounding shares](splits.md#rounding) and [choosing suggested payments](settlement.md#plans).

### Account links

An [account](#membership) may be linked to at most one member in a group.
Each member may have at most one linked account.

Expenses, payments, split participation and balances belong to the member.
The [edit history](ledger.md#history) preserves the identity of the account that made each change and the member linked to it at the time.

**Changing an account link has no effect on the group’s finances or the authorship of earlier changes.**

## Rules for Circles

A Circle starts with its founding members and an empty ledger.
Membership is fixed at creation.
All Circle members have linked accounts.

## Rules for Trips

| Operation | Before | After |
| --- | --- | --- |
| Join as a new member | Account not linked to a member of this Trip | New spot with a linked account |
| Add an NPC | No spot | New NPC spot |
| Claim a spot | NPC | Same member with a linked account |
| Unclaim a spot | Member with a linked account | Same member as an NPC |
| [Remove an NPC spot](#removing-an-npc-spot) | NPC with no references in undeleted entries | No spot |

### Adding members

Each new member starts with a zero balance.
They join [existing splits](splits.md#participants) only when explicitly included.

### Claiming and unclaiming a spot

Claiming an NPC spot links an account to the existing member.
Unclaiming removes that link.
In both cases the member keeps their [group-member ID](#identity), entries and balance.

**Any Trip member with a linked account may unclaim their spot, regardless of how they joined.**

This applies even after they have recorded entries.
They can [correct any mistakes](ledger.md#edits) separately.

> [!example]- Claiming the wrong spot
> Jo accidentally claims Alex’s spot and records a dinner that Maya paid for.
> Jo unclaims the spot and rejoins as herself.
>
> The dinner remains in the ledger with Maya as the payer.
> The edit history still identifies Jo as the person who recorded it.

### Removing an NPC spot

Any Trip member with a linked account may remove an NPC spot only if no undeleted expense, payment or [named split definition](splits.md#agreements) references it.

Even a member with a zero balance may still appear on an expense, in a payment or in an earlier split definition.

Removing a spot ends the member’s participation in the Trip.
Future selections of [*Everyone*](splits.md#participants) exclude them.

Earlier entries and corrections remain available in the [edit history](ledger.md#history).
References in the edit history alone do not prevent removal.

> [!example]- Correcting a duplicate membership
> Maya adds Jo as an NPC.
> Jo later joins as a new member without realizing she already has a spot.
>
> The group corrects any expenses, payments and split definitions that refer to the duplicate spot.
> Jo unclaims it and claims her original spot.
> The duplicate can now be removed.
>
> The edit history preserves the original entries and their corrections.

### Ending a Trip

Any Trip member with a linked account may mark the Trip as ended.
Members with linked accounts retain access to their balances and may still [record payments](payments.md#recording), enter late expenses and [make corrections](ledger.md#edits).

Ending a Trip leaves its balances intact, so an ended Trip can still have [unsettled members](balances.md#settlement-status).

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
> Trips may include substantial numbers of [NPCs](#members-without-linked-accounts).
> A 12-person Trip might have six members with linked accounts, only two of whom regularly maintain the ledger.
> NPCs routinely pay for [expenses](expenses.md), share receipts and make [transfers](payments.md).

### Design priorities

Tabacus should accommodate groups of up to 20 members comfortably.
Larger groups fall outside the primary audience.

A Trip should remain practical to manage even when most members have no linked account.
For example, two members should be able to maintain the ledger and coordinate settlement for a 12-person Trip with ten NPCs.

Design decisions should favor cooperation between trusted members.
Preventing intentional dishonesty is a secondary consideration.

## Joining and managing Trips

### Invitations

Members can share a Trip invitation link with the group.
When someone opens the link, Tabacus checks whether their account is already linked to a member of the Trip.

| Situation | Experience |
| --- | --- |
| Their account is already linked to a member | Open the Trip. |
| They’re joining a Trip with NPCs | Claim an existing spot or join as a new member. |
| They’re joining a Trip without NPCs | Join as a new member. |

Tabacus explains that the option to join as a new member is for people who haven’t already been added to the Trip.

### Claiming a spot

Before someone claims a spot, Tabacus asks for confirmation and explains that the member’s existing expenses, payments and balance will be preserved.

### Unclaiming a spot

Before a member unclaims a spot, Tabacus explains that existing entries and balances will remain unchanged.
If the member has recorded entries, they can review them before confirming.
This gives them an opportunity to correct any mistakes made while using the wrong spot.

### When removal is blocked

When Tabacus blocks [removal of an NPC spot](#removing-an-npc-spot), it identifies the expenses, payments and split definitions that still reference the spot.
Members can [correct those entries](ledger.md#edits) before trying again.

### Active Trips

An ended Trip leaves the active Trips list.
