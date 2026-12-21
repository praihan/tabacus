---
scope: Entries, dates, corrections and history
---
# The group ledger

The **ledger** is a [group’s](groups.md) record of expenses, payments and named split definitions.
An **entry** is a dated record of an expense, payment or named split definition in a group’s ledger.

Current entries determine the members’ [balances](balances.md).
The [edit history](#history) explains how the entries changed.

## Rules for ledger entries

| Entry | What it records | Date |
| --- | --- | --- |
| [Expense](expenses.md) | A merchant charge, contributions, refunds and the agreed split | [Expense date](expenses.md#recording) |
| [Payment](payments.md) | The sender, recipient and applied amount | [Payment date](payments.md#recording) |
| [Named split definition](splits.md#agreements) | The participants and proportions of a reusable agreement | [Effective date](splits.md#dates) |

A Circle accepts entries only from its own members.
Edits and deletions belong to the history of the entry they affect.

> [!example]+ Three entries settle September’s rent
> Maya and Jo share an apartment.
> Their Circle starts with an empty ledger.
>
> | Date | Entry | Details |
> | --- | --- | --- |
> | Sep 1 | Named split definition | *Rent* assigns 60% to Maya and 40% to Jo. |
> | Sep 28 | Expense | Maya pays $1,000 using *Rent*. |
> | Sep 29 | Payment | Jo sends Maya $400. |
>
> Both members are settled.
> If they later correct the agreement to 50/50, Jo’s share becomes $500.
> Her $400 payment still counts, [leaving $100 due](balances.md#corrections).

The expense date selects the applicable definition of a [named split](splits.md#agreements).
The resulting [shares](expenses.md) and the members’ [net contributions](expenses.md#recording) enter the [balance calculation](balances.md#calculation).
Each payment affects balances by its [applied amount](payments.md#recording).
Tabacus uses the resulting debts and credits to build a [settlement plan](settlement.md).

```mermaid
flowchart TD
    accTitle: How ledger entries determine a settlement plan
    accDescr: An expense determines net contributions and shares, using a dated definition for a named split. Net contributions, shares and the applied amounts of payments determine balances. Group-member IDs break ties in rounding and settlement.
    expense[Expense] --> contributions[Net contributions]
    expense -->|Saved split| shares[Expense shares]
    terms[Named split definition] -->|If applicable| shares
    contributions --> balances[Member balances]
    shares --> balances
    payment[Payment] -->|Applied amount| balances
    balances --> plan[Settlement plan]
    ids[Group-member IDs] -.->|Rounding ties| shares
    ids -.->|Plan ties| plan
```

### Dates

Each entry date identifies a calendar day.
A member may [choose an expense date](expenses.md#date) that differs from the day the expense is entered.

Entries on the same date follow the order in which they were added, with one exception.
**A named split definition takes effect at the start of its effective date.**
It applies even to expenses already entered for that day using the [named split](splits.md#dates).

> [!example]- An evening change affects breakfast
> Maya records Saturday’s breakfast using *Meals* and lunch using a one-off split.
> Both expenses are divided equally.
> That evening Jo changes *Meals* effective Saturday.
> Only breakfast is recalculated.

## Rules for corrections

### Edits

Any [group member with a linked account](groups.md#membership) may enter or edit an expense or payment, including one between other members.
They may also [change a named split definition](splits.md#changes).

**A saved edit takes effect immediately.**
An expense or split correction can [reopen a settled balance](balances.md#corrections).
Recorded payments retain their applied amounts.

### Deletions

Any group member with a linked account may delete an expense, payment or named split definition entered by mistake.
Tabacus excludes the deleted entry from calculations.
The [edit history](#history) keeps the entry and identifies who deleted it.

Deleting a definition can affect several expenses.
The [rules for changing a definition](splits.md#changes) govern whether the deletion can take effect.

### History

The **edit history** records every change the group accepts, including additions, corrections and deletions.
For each change, it records the following details.

- The [account](groups.md#identity) that made the change.
- The group member linked to that account at the time.
- What changed.
- The instant the group accepted the change.

Earlier changes retain their original authorship when someone [claims or unclaims a spot](groups.md#claiming-and-unclaiming-a-spot) or [removes an NPC spot](groups.md#removing-an-npc-spot).
The edit history retains the identity of removed members wherever they appear in earlier entries or corrections.

Changes appear in acceptance order, the sequence in which the group accepted them.
This order holds even when two changes share a timestamp.
The date of acceptance can differ from the expense date, payment date or effective date recorded on the entry.

> [!example]- A September payment recorded in October
> Jo pays Maya on September 29 and records the payment on October 1.
> The payment date is September 29.
> The history records the instant the group accepted the entry on October 1.

## Conflicting edits

If an entry changes while a member is editing it, Tabacus preserves their draft and asks them to review the latest version before saving.

This applies even when the edits affect different fields.
For example, correcting who paid an expense could otherwise undo someone else’s correction to the amount.

Members must also review any changes to an entry before deleting it.
If the entry has already been deleted, Tabacus informs the member and prevents further edits.

Changes to other entries do not interrupt an edit.

## Deleting an entry

The *Delete* action applies to the selected entry.
When two members [record the same payment](payments.md#duplicates), either copy can be removed.
