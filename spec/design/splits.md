---
scope: Participants, weights, rounding and dated agreements
---

# Splits

A **split** is an agreement specifying which [group members](groups.md#membership) share the [final cost of an expense](expenses.md#recording) and how they divide it.
Each member included in the split is a **participant**.

An agreement can apply to a single expense or to many expenses over time.

## Rules for sharing an expense

### Agreements

Each [expense](expenses.md) uses the split saved on it.

- A **one-off split** is an agreement for dividing the cost of a single expense, independent of subsequent changes to named splits.
- A **named split** is a reusable agreement for dividing expenses within a group.
  A **named split definition** specifies the participants and proportions of a named split from a particular [effective date](#dates).
  The [expense date](expenses.md#recording) selects the applicable definition.

A group may choose a default named split.
The expense form [preselects it](expenses.md#default) when it has a definition in effect on the expense date.
Saving a one-off split preserves that particular agreement even if it initially assigns the same shares as the group’s default.

> [!example]- Two expenses start with the same proportions
> Maya and Jo split two expenses 50/50.
> One uses *Rent* and the other uses a one-off split.
> A correction to the applicable *Rent* definition recalculates the first expense.
> The second retains its original shares.

### Methods

A split may include the entire group or a subset of its members.
A named split requires [at least one participant](../scenarios/splits/test_participants.py).

A proportional split preserves the agreed proportions when the final cost changes, allowing Tabacus to recalculate each participant’s monetary [share](expenses.md).

A **weight** is a number that determines the relative size of a participant’s share before rounding.
Before rounding, a participant with a weight of two takes twice the share of a participant with a weight of one.

| Method | Agreement |
| --- | --- |
| *Equal* | All participants have the same weight. |
| *By shares* | Each participant has a positive whole-number weight. |
| *By percentage* | Each participant covers the agreed percentage of the final cost. |
| *By exact amount* | Each participant covers a specified monetary amount. Available only for one-off splits. |

The first three methods are proportional.
An exact split fixes each participant’s share as a monetary amount, so a change in final cost requires revised amounts.
The revised shares must [add up to the new final cost](expenses.md#corrections).

### Everyone

Selecting *Everyone* includes the group’s current members, including [Trip NPCs](groups.md#membership).
The split retains those participants.
A later arrival joins the split only when explicitly included.
This keeps an existing agreement stable as the group grows.

> [!example]- A fourth camper joins the Trip
> Three campers share *Meals* equally.
> When Jo joins the Trip, a new dinner using *Meals* still splits three ways.
> A one-off split can include all four for a single dinner.
> A dated change to *Meals* can include Jo for subsequent meals.

### Rounding

Tabacus rounds proportional shares independently for each expense.

1. Calculate each participant’s unrounded share of the final cost in cents.
2. Round each share down to whole cents.
3. Distribute the remaining cents one at a time in descending order of fractional remainder.
   Resolve ties by [member order](groups.md#identity).

The rounded shares sum to the final cost, even when the agreed proportions cannot be represented exactly in whole cents.
A participant whose [share rounds to zero](../scenarios/expenses/test_rounding.py) remains a participant in the split.

> [!example]- Dividing $10 equally among three participants
> Maya (ID 2), Leo (ID 5) and Jo (ID 8) each receive a share of $3.33 after rounding down.
> The remainders tie.
> Maya has the lowest ID, so the extra cent brings her share to $3.34.
>
> See the [accepted rounding scenarios](../scenarios/expenses/test_rounding.py).

## Rules for dated agreements

### Dates

The effective date is the first day a named split definition applies.
For an expense with a named split, Tabacus selects that split’s latest definition with an effective date on or before the [expense date](expenses.md#recording).
A definition applies from the [start of its effective date](ledger.md#dates), including to expenses already entered for that day.

Each named split has at most one definition per date.
A correction to that day’s terms edits the existing definition.
If no definition applies on the expense date, Tabacus [rejects the expense](../scenarios/splits/test_bill_dates.py) and identifies the expense, split and date.

> [!example]- September rent entered in October
> *Rent* is 60/40 from September 1 and 50/50 from October 1.
> A $1,000 expense entered in October but dated September 28 uses 60/40.
>
> Correcting the September definition to 70/30 changes that expense’s shares to $700 and $300.
> October expenses still use 50/50.
> A September expense with a one-off split keeps its own agreement.

### Changes

Any [group member with a linked account](groups.md#membership) may add, correct or move a definition to another date, including the initial definition.
They may also [delete a mistaken definition](ledger.md#deletions).

Adding, editing, moving or deleting a definition recalculates every affected expense.
Each uses the latest remaining definition of its chosen split effective on or before the expense date.
An earlier definition can therefore take effect again when a later one is removed.

**Tabacus rejects the entire change if it would leave any undeleted expense without a valid definition of its chosen split.**
Every expense must still have an agreement from which to calculate its shares.

A change can [reopen a settled balance](balances.md#corrections).
Recorded payments retain their [applied amounts](payments.md#recording).

## Showing affected expenses

When Tabacus blocks a change, it identifies the expenses that would lose their applicable definition.

> [!example]- Why only one rent definition can be deleted
> *Rent* is 60/40 from September 1 and 50/50 from October 1.
> The ledger includes a September 15 expense and a $1,000 October expense.
>
> - Deleting the October definition makes the October expense fall back to September’s terms.
>   Its shares become $600 and $400.
> - Deleting the September definition instead would leave the September expense without terms.
>   Tabacus blocks the deletion and identifies the September 15 expense.

See the accepted stories about [expense dates](../scenarios/splits/test_bill_dates.py) and [correcting settled rent](../scenarios/splits/test_corrections.py).
