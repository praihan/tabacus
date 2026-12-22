---
scope: Participants, weights, rounding and dated agreements
---

# Splits

A **split** is an agreement specifying which [group members](groups.md#membership) share the [final cost of an expense](expenses.md) and how they divide it.
A **participant** is a group member included in a split.

An agreement can apply to a single expense or to many expenses over time.

## Rules for sharing an expense

### Agreements

Each [expense](expenses.md) uses the split saved on it.

- A **one-off split** is an agreement for dividing the cost of a single expense, independent of subsequent changes to named splits.
- A **named split** is a reusable agreement for dividing expenses within a group.
  A **named split definition** is a [dated version](#dates) of a named split that specifies who participates and in what proportions.
  The [expense date](expenses.md#recording) selects the applicable definition.

A group may choose a [default named split](expenses.md#default-split) for the expense form.
A one-off split stays independent even when its shares initially match the default.

> [!example]- Two expenses start with the same proportions
> Maya and Jo split two expenses 50/50.
> One uses *Rent* and the other uses a one-off split.
> A correction to the applicable *Rent* definition recalculates the first expense.
> The second retains its original shares.

### Participants

A split may include the entire group or a subset of its members.
Every split requires at least one participant.

Selecting *Everyone* adds all current group members to the split, including [Trip NPCs](groups.md#members-without-linked-accounts).
The split retains those participants.
Later arrivals join only when explicitly included, keeping the agreement stable as the group grows.

> [!example]- A fourth camper joins the Trip
> Three campers share *Meals* equally.
> When Jo joins the Trip, a new dinner using *Meals* still splits three ways.
> A one-off split can include all four for a single dinner.
> A dated change to *Meals* can include Jo for subsequent meals.

### Methods

#### Proportional splits

A **proportional split** assigns each participant a fixed proportion of the final cost.
When only the final cost changes, Tabacus keeps the same participants and recalculates their monetary [shares](expenses.md) using the agreed proportions.

A **weight** is a number that determines the relative size of a participant’s share before rounding.
A weight of two gives a participant twice the unrounded share of someone with a weight of one.

| Method | Agreement |
| --- | --- |
| *Equal* | All participants have the same weight. |
| *By shares* | Each participant has a positive whole-number weight. |
| *By percentage* | Each participant covers the agreed percentage of the final cost. |

For *By percentage*, each participant’s percentage must be greater than zero and have at most two decimal places.
The percentages must total exactly 100%.
Members can use *Equal* or *By shares* for proportions that cannot be expressed exactly at this precision, such as thirds.

#### Exact amounts

An **exact split** assigns each participant a fixed monetary amount of zero or more.
*By exact amount* is available only for [one-off splits](#agreements).
A member assigned $0 remains a participant, even when the entire expense costs $0.

If the final cost changes, members must revise the amounts to [add up to the new final cost](expenses.md#corrections).

### Rounding

Tabacus rounds proportional shares independently for each expense.

1. Calculate each participant’s unrounded share of the final cost in cents.
2. Round each share down to whole cents.
3. Distribute the remaining cents one at a time in descending order of fractional remainder.
   Resolve ties by [member order](groups.md#identity).

The rounded shares sum to the final cost, even when the agreed proportions cannot be represented exactly in whole cents.
A participant whose share rounds to zero remains a participant in the split.

> [!example]- Dividing $10 equally among three participants
> Maya (ID 2), Leo (ID 5) and Jo (ID 8) each receive a share of $3.33 after rounding down.
> The remainders tie.
> Maya has the lowest ID, so the extra cent brings her share to $3.34.

## Rules for dated agreements

### Dates

The effective date is the first day a named split definition applies.
For each expense using a named split, Tabacus selects that split’s latest definition with an effective date on or before the [expense date](expenses.md#recording).
A definition applies from the [start of its effective date](ledger.md#dates), even to expenses already entered for that day.

Each named split has at most one definition per date.
A correction to that day’s terms edits the existing definition.
If no definition applies on the expense date, Tabacus rejects the expense and identifies the expense, split and date.

> [!example]- September rent entered in October
> *Rent* is 60/40 from September 1 and 50/50 from October 1.
> A $1,000 expense entered in October but dated September 28 uses 60/40.
>
> Correcting the September definition to 70/30 changes that expense’s shares to $700 and $300.
> October expenses still use 50/50.
> A September expense with a one-off split keeps its own agreement.

### Changes

Any [group member with a linked account](ledger.md#who-can-change-the-ledger) may add or change a definition, including the initial one.
They may also [delete a definition entered by mistake](ledger.md#deletions).

Adding, editing, moving or deleting a definition recalculates every affected expense.
Each uses the [latest remaining definition](#dates) of its chosen split effective on or before the expense date.
Removing a definition can therefore bring an earlier one back into effect.
Members can move a definition and revise its terms in the same edit.
The definition keeps its ID and cannot move onto a date already occupied by another definition of the same split.

**Tabacus rejects the entire change if it would leave any undeleted expense without a valid definition of its chosen split.**
Every expense must still have an agreement from which to calculate its shares.

Recalculating shares can [reopen a settled balance](balances.md#corrections).

### Recalculation limit

**In both Circles and Trips, a single change to a named split definition may affect at most 1,000 existing expenses.**
Tabacus rejects the entire change if adding, editing, moving or deleting the definition would exceed this limit.

For a new definition, Tabacus first checks that its ID is unique in the group and that the split has no definition on the same [effective date](#dates).
For a correction, it first checks that the definition belongs to the chosen split and that no other definition occupies the proposed date.
In both cases, Tabacus then checks that all participants belong to the group before counting affected expenses.
This lets members see what needs correcting in the agreement even when it covers more than 1,000 expenses.

An undeleted expense counts if it switches definitions or if its participants or agreed proportions change.
Each such expense counts once, even if [rounding](#rounding) leaves its monetary shares unchanged.

Adding a definition affects only expenses using that named split on or after its effective date.
The count stops before the next definition of the same split takes effect, if there is one.

When only the effective date changes, expenses that keep the same definition need no recalculation and do not count.
For a move with revised terms, Tabacus compares each expense’s agreement before and after the entire edit.

This limit [bounds the work of a single change](principles.md#bound-the-reach-of-recalculations) while leaving room to revise an agreement across years of household bills or an entire Trip.
Members can keep using a split for more than 1,000 expenses and [correct individual expenses](expenses.md#corrections) regardless of their age.

## Showing affected expenses

For a valid change, members can review the following details before saving.

- The period the change applies to, including whether it has an end date.
- How many existing expenses would have different shares.
- How each affected member’s balance would change.

Members can compare the current and proposed shares on individual expenses, even when the changes cancel out and balances stay the same.

If a change exceeds the [recalculation limit](#recalculation-limit), Tabacus explains that it would affect more than 1,000 expenses.
If Tabacus rejects a change because expenses would lose their applicable definition, it identifies those expenses.

> [!example]- Covering September’s parking
> Maya and Jo split a $100 monthly parking bill equally.
> September and October are already settled.
>
> Jo wants to cover September’s parking herself.
> She changes *Parking* to assign the full cost to her from September 1.
>
> Before saving, Jo sees that **both September and October would change**.
> She would owe $100 instead of the $50 she expected.
