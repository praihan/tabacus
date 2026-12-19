---
scope: Entries, dates, corrections and history
---
# The group ledger

The **ledger** is a [group’s](groups.md) record of expenses, payments and split definitions.
Current entries determine the members’ balances.
The edit history explains how the entries changed.

## Rules for ledger entries

The ledger contains three kinds of dated entries.

| Entry | What it records | Date |
| --- | --- | --- |
| [Expense](expenses.md) | A merchant charge, contributions, refunds and the agreed split | Bill date |
| [Payment](payments.md) | Money transferred between members and the amount applied to the group | Payment date |
| [Named split definition](splits.md#dates) | The participants and proportions of a reusable agreement | Effective date |

Only [members of a Circle](../scenarios/groups/test_scope.py) can add entries to its ledger.
Edits and deletions belong to the history of the entry they affect.

> [!example]+ Three entries settle September’s rent
> Maya and Jo share an apartment.
> Their Circle starts with an empty ledger.
>
> | Date | Entry | Details |
> | --- | --- | --- |
> | Sep 1 | Split definition | *Rent* assigns 60% to Maya and 40% to Jo. |
> | Sep 28 | Expense | Maya pays $1,000 using *Rent*. |
> | Sep 29 | Payment | Jo sends Maya $400. |
>
> Both members are settled.
> If they later correct the agreement to 50/50, Jo’s share becomes $500.
> Her $400 payment still counts, [leaving $100 due](balances.md#corrections).

The bill date selects the applicable terms of a named split.
Both the resulting expense shares and the members’ contributions enter the [balance calculation](balances.md#calculation).
Payments affect balances directly.
The group’s balances determine the debts and credits in a [settlement plan](settlement.md#plans).

```mermaid
flowchart TD
    accTitle: How ledger entries determine settlement suggestions
    accDescr: An expense determines contributions and shares, using a dated definition for a named split. Contributions, shares and payments determine balances. Member IDs break ties in rounding and settlement.
    expense[Expense] --> contributions[Net contributions]
    expense -->|Saved split| shares[Expense shares]
    terms[Named split definition] -->|If applicable| shares
    contributions --> balances[Member balances]
    shares --> balances
    payment[Payment] --> balances
    balances --> plan[Settlement suggestions]
    ids[Group-member IDs] -.->|Rounding ties| shares
    ids -.->|Plan ties| plan
```

### Dates

Each entry date identifies a calendar day.
A member may choose a [bill date](expenses.md#date) that differs from the date of entry.

Entries on the same date follow entry order, with one exception.
**Named split definitions take effect at the start of their effective day**, including for expenses already entered for that day using the [named split](splits.md#dates).

> [!example]- An evening change affects breakfast
> Maya records Saturday’s breakfast using *Meals* and lunch using a one-off split.
> Both bills are divided equally.
> That evening Jo changes *Meals* effective Saturday.
> Only breakfast is recalculated.
>
> See the [breakfast and lunch story](../scenarios/splits/test_bill_dates.py).

## Rules for corrections

### Edits

Any member of a Circle or Trip may enter or edit an expense or payment, including one between other members.
Any member may also [change a named split definition](splits.md#changes).

**A saved edit takes effect immediately.**
An expense or split correction can [reopen a settled balance](balances.md#corrections).
Recorded payments retain the amounts applied to the group.

### Deletions

Any member may delete an expense, payment or named split definition entered by mistake.
Tabacus excludes the deleted entry from calculations and retains it in the edit history along with the identity of the member who deleted it.

Deleting a definition can affect several expenses.
The [rules for changing a definition](splits.md#changes) govern whether the deletion can take effect.

### History

The edit history records who made each change, what changed and the instant the group accepted it.
Edits appear in **acceptance order**, including when [two edits share a timestamp](../scenarios/groups/test_history.py).
The date of acceptance can differ from the bill date, payment date or effective date recorded on the entry.

> [!example]- A September payment recorded in October
> Jo pays Maya on September 29 and records the payment on October 1.
> The payment date is September 29.
> The history records the instant the group accepted the entry on October 1.

## Deleting an entry

The **Delete** action applies to the selected entry.
When two members [record the same transfer](payments.md#duplicates), either copy can be removed.
