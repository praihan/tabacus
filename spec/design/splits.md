---
scope: Participants, weights, rounding and dated agreements
---

# Splits

A **split** is an agreement specifying which [group members](groups.md#membership) share the [final cost of an expense](expenses.md#recording) and how they divide it.
Each member included in the split is a **participant**.

An agreement can apply to a single bill or to many bills over time.

## Rules for sharing a bill

### Agreements

Each [expense](expenses.md) uses the split saved on it.

- A **one-off split** records the agreement on that expense alone.
- A **named split** is a reusable agreement in one group.
  A **named split definition** specifies its participants and their proportions from a particular [effective date](#dates).
  The [bill date](expenses.md#recording) selects the applicable definition.

A group may choose a **default named split**, the agreement the expense form [preselects when it applies](expenses.md#default).
Saving a one-off split preserves that particular agreement even if it initially assigns the same shares as the group’s default.

> [!example]- Two bills start with the same shares
> Maya and Jo split two bills 50/50.
> One uses *Rent* and the other uses a one-off split.
> A correction to the applicable *Rent* definition recalculates the first bill.
> The second retains its original shares.

### Methods

A split may include the entire group or a subset of its members.
A named split requires [at least one participant](../scenarios/splits/test_participants.py).

A **proportional split** assigns each participant a proportion of the final cost.
When the final cost changes, Tabacus recalculates each [share](expenses.md) using the agreed proportions.

A **weight** expresses a participant’s proportion relative to the other participants.
Before rounding, a participant with a weight of two takes twice the share of a participant with a weight of one.

| Method | Agreement |
| --- | --- |
| *Equal* | All participants have the same weight. |
| *By shares* | Each participant has a positive whole-number weight. |
| *By percentage* | Each participant covers the agreed percentage of the final cost. |
| *By exact amount* | Each participant covers a specified monetary amount. Available only for one-off splits. |

The first three methods are proportional.
An **exact split** fixes each participant’s share as a monetary amount.
If the final cost changes, the revised shares must [add up to the new final cost](expenses.md#corrections).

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

The **effective date** is the first day a named split definition applies.
For an expense with a named split, Tabacus selects that split’s latest definition with an effective date on or before the [bill date](expenses.md#recording).
A definition applies from the [start of its effective date](ledger.md#dates), including to bills already entered for that day.

Each named split has at most one definition per date.
A correction to that day’s terms edits the existing definition.
If no definition applies on the bill date, Tabacus [rejects the expense](../scenarios/splits/test_bill_dates.py) and identifies the bill, split and bill date.

> [!example]- September rent entered in October
> *Rent* is 60/40 from September 1 and 50/50 from October 1.
> A $1,000 bill entered in October but dated September 28 uses 60/40.
>
> Correcting the September definition to 70/30 changes that bill’s shares to $700 and $300.
> October bills still use 50/50.
> A September bill with a one-off split keeps its own agreement.

### Changes

Any [group member with a linked account](groups.md#membership) may add, correct or move a definition to another date, including the initial definition.
They may also [delete a mistaken definition](ledger.md#deletions).

Adding, editing, moving or deleting a definition recalculates every affected expense.
Each uses the latest remaining definition of its chosen split effective on or before its bill date.
An earlier definition can therefore take effect again when a later one is removed.

**Tabacus rejects the entire change if it would leave any undeleted expense without a valid definition of its chosen split.**
Every bill must still have an agreement from which to calculate its shares.

A change can [reopen a settled balance](balances.md#corrections).
Recorded payments retain their [applied amounts](payments.md#recording).

## Showing affected bills

When Tabacus blocks a change, it identifies the bills that would lose their applicable definition.

> [!example]- Why only one rent definition can be deleted
> *Rent* is 60/40 from September 1 and 50/50 from October 1.
> The ledger includes a September 15 bill and a $1,000 October bill.
>
> - Deleting the October definition makes the October bill fall back to September’s terms.
>   Its shares become $600 and $400.
> - Deleting the September definition instead would leave the September bill without terms.
>   Tabacus blocks the deletion and identifies the September 15 bill.

See the accepted stories about [bill dates](../scenarios/splits/test_bill_dates.py) and [correcting settled rent](../scenarios/splits/test_corrections.py).
