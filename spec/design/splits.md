---
scope: Participants, proportions, rounding and dated agreements
---

# Splits

A **split** defines which members share the [final cost of an expense](expenses.md#recording)
and how much each member bears. An agreement can apply to a single bill
or to many bills over time.

## Rules for sharing a bill

### Agreements

Each expense uses the split saved on it.

- A **one-off split** records the agreement on that expense alone.
- A **named split** is a reusable agreement in one group. Each dated
  **definition** specifies the participants and their proportions.
  The [bill date](#dates) selects the applicable definition.

A group may designate a named split as the [default for new expenses](expenses.md#default).
Saving a one-off split preserves that particular agreement even if it
initially assigns the same shares as the group’s default.

> [!example]- Two bills start with the same shares
> Maya and Jo split two bills 50/50. One uses *Rent* and the other
> uses a one-off split. A correction to the applicable *Rent* definition
> recalculates the first bill. The second retains its original shares.

### Methods

A split may include the entire group or a subset of its members.
A named split requires [at least one participant](../scenarios/splits/test_participants.py).

| Method | Share of the final cost |
| --- | --- |
| **Equal** | Each participant has one share. |
| **By shares** | Each participant has a positive whole number of shares. Two shares carry twice the weight of one. |
| **By percentage** | Each participant covers the agreed percentage. |
| **By exact amount** | Each participant covers a specified amount. Available only for one-off splits. |

The first three methods are **proportional**. When the final cost changes,
Tabacus recalculates the shares using the agreed proportions. An exact
split requires [amounts that sum to the revised final cost](expenses.md#corrections).

### Everyone

Selecting *Everyone* includes the group’s current members, including
[Trip NPCs](groups.md#membership). The split retains those participants.
A later arrival joins the split only when explicitly included. This
keeps an existing agreement stable as the group grows.

> [!example]- A fourth camper joins the Trip
> Three campers share *Meals* equally. When Jo joins the Trip, a new
> dinner using *Meals* still splits three ways. A one-off split can
> include all four for a single dinner. A dated change to *Meals* can
> include Jo for subsequent meals.

### Rounding

Tabacus rounds proportional shares independently for each expense.

1. Calculate each participant’s unrounded share of the final cost in cents.
2. Round each share down to whole cents.
3. Distribute the remaining cents one at a time in descending order of
   fractional remainder. Resolve ties by [member order](groups.md#identity).

The rounded shares sum to the final cost, even when the agreed proportions
cannot be represented exactly in whole cents.

> [!example]- Three equal shares of $10
> Maya (ID 2), Leo (ID 5) and Jo (ID 8) each receive a share of $3.33
> after rounding down. The remainders tie. Maya has the lowest ID,
> so the extra cent brings her share to $3.34.
>
> See the [accepted rounding scenarios](../scenarios/expenses/test_rounding.py).

## Rules for dated agreements

### Dates

For an expense with a named split, Tabacus selects the latest definition
of **that split** effective on or before the bill date. A definition applies from
the [start of its effective day](ledger.md#dates), including to bills
already entered for that day.

Each named split has at most one definition per date. A correction to
that day’s terms edits the existing definition. If no definition applies
on the bill date, Tabacus [rejects the expense](../scenarios/splits/test_bill_dates.py)
and identifies the bill, split and bill date.

> [!example]- September rent entered in October
> *Rent* is 60/40 from September 1 and 50/50 from October 1. A $1,000
> bill entered in October but dated September 28 uses 60/40.
>
> Correcting the September definition to 70/30 changes that bill’s
> shares to $700 and $300. October bills still use 50/50. A September
> bill with a one-off split keeps its own agreement.

### Changes

Any group member may add, correct or move a definition to another date,
including the initial definition. Members may also
[delete a mistaken definition](ledger.md#deletions).

Adding, editing, moving or deleting a definition recalculates every
affected expense. Each uses the latest remaining definition of its
chosen split effective on or before its bill date. An earlier definition
can therefore take effect again when a later one is removed.

**Tabacus rejects the entire change if it would leave any undeleted
expense without a valid definition of its chosen split.** Every bill
must still have an agreement from which to calculate its shares.

A change can [reopen a settled balance](balances.md#corrections).
Recorded payments retain their amounts.

## Showing affected bills

When Tabacus blocks a change, it identifies the bills that would lose
their applicable definition.

> [!example]- Why only one rent definition can be deleted
> *Rent* is 60/40 from September 1 and 50/50 from October 1. The ledger
> includes a September 15 bill and a $1,000 October bill.
>
> - Deleting the October definition makes the October bill fall back
>   to September’s terms. Its shares become $600 and $400.
> - Deleting the September definition instead would leave the September
>   bill without terms. Tabacus blocks the deletion and identifies the
>   September 15 bill.

See the accepted stories about [bill dates](../scenarios/splits/test_bill_dates.py)
and [correcting settled rent](../scenarios/splits/test_corrections.py).
