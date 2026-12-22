---
scope: Entries, permissions, dates, corrections and history
---
# The group ledger

The **ledger** is a [group’s](groups.md) record of expenses, payments and named split definitions.
An **entry** is a dated record of an expense, payment or named split definition in a group’s ledger.

Current entries determine the members’ [balances](balances.md).
The [edit history](#history) explains how the entries changed.

## Rules for ledger entries

| Entry | What it records | Date |
| --- | --- | --- |
| [Expense](expenses.md) | The final cost, contributions and the agreed split | [Expense date](expenses.md#recording) |
| [Payment](payments.md) | The sender, recipient and applied amount | [Payment date](payments.md#recording) |
| [Named split definition](splits.md#agreements) | The participants and proportions of a reusable agreement | [Effective date](splits.md#dates) |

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

### Entry identity

Each expense, payment and named split definition has an ID unique among entries of its kind within the group.
Tabacus rejects attempts to add another entry of the same kind with the same ID, including retries after a correction or deletion.
Matching details alone do not establish that two entries are duplicates.

### From entries to settlement

For an expense using a [named split](splits.md#agreements), the expense date selects the applicable definition.
Tabacus [calculates balances](balances.md#calculation) from each member’s [contributions](expenses.md#payers-and-contributions), [shares](expenses.md) and the [applied amounts](payments.md#recording) of payments sent and received.
Tabacus uses the resulting debts and credits to build a [settlement plan](settlement.md).

```mermaid
flowchart TD
    accTitle: How ledger entries determine a settlement plan
    accDescr: An expense determines contributions and shares, using a dated definition for a named split. Contributions, shares and the applied amounts of payments determine balances. Group-member IDs break ties in rounding and settlement.
    expense[Expense] --> contributions[Contributions]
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

An entry’s date identifies a calendar day, which can differ from the day the group accepted the entry.
For example, a member may [choose an expense date](expenses.md#expense-date) that differs from the day they enter it.
The [edit history](#history) records the instant the group accepted each change.

Expenses and payments affect current balances as soon as the group accepts them, even when dated in the future.
The expense date determines which named split definition applies, regardless of when either entry was recorded.

Entries on the same date follow the order in which they were added, with one exception.
**A named split definition takes effect at the start of its effective date.**
It applies even to expenses already entered for that day using the [named split](splits.md#dates).

> [!example]- An evening change affects breakfast
> Maya records Saturday’s breakfast using *Meals* and lunch using a one-off split.
> Both expenses are divided equally.
> That evening Jo changes *Meals* effective Saturday.
> Only breakfast is recalculated.

### Who can change the ledger

A Circle accepts entries only from its own members.
In a Circle or Trip, any [member with a linked account](groups.md#account-links) may make these changes.

- Record or edit expenses and payments for themselves or on behalf of other members, including [NPCs](groups.md#members-without-linked-accounts).
- Add a [named split definition](splits.md#changes), correct its terms or move it to another date.
- [Delete an entry](#deletions) made by mistake.

## Rules for corrections

### Edits

The [same permissions](#who-can-change-the-ledger) apply whether members correct their own entries or someone else’s.
**A saved edit takes effect immediately.**
The entry keeps its ID and original position in the order of addition.
The [history](#history) records the correction separately, preserving who made the original entry.
Correcting an expense, [payment](payments.md#corrections) or split can [reopen a settled balance](balances.md#corrections).

Correcting an expense or split never requires members to revise recorded payments.
All payments, including [debt forgiveness](payments.md#debt-forgiveness), retain their [applied amounts](payments.md#recording).

### Deletions

Tabacus excludes a deleted entry from calculations.
The [edit history](#history) keeps the entry and identifies who deleted it.
A deleted entry cannot be edited or deleted again.
Its [ID stays reserved](#entry-identity) so a delayed retry cannot recreate it.

Deleting a definition can affect several expenses.
The [rules for changing a definition](splits.md#changes) govern whether the deletion can take effect.

### History

The **edit history** records every change the group accepts, including additions, corrections and deletions.
For each change, it records the following details.

- The [account](groups.md#membership) that made the change.
- The group member linked to that account at the time.
- What changed.
- The instant the group accepted the change.

Changes appear in acceptance order, the sequence in which the group accepted them.
This order holds even when two changes share a timestamp.

> [!example]- A September payment recorded in October
> Jo pays Maya on September 29 and records the payment on October 1.
> The payment date is September 29.
> The history records the instant the group accepted the entry on October 1.

Earlier changes retain their original authorship when someone [claims or unclaims a spot](groups.md#claiming-and-unclaiming-a-spot) or [removes an NPC spot](groups.md#removing-an-npc-spot).
The edit history retains the identity of removed members wherever they appear in earlier entries or corrections.

## Conflicting edits

If an entry changes while a member is editing it, Tabacus preserves their draft and asks them to review the latest version before saving.

This applies even when the edits affect different fields.
For example, correcting who paid an expense could otherwise undo someone else’s correction to the amount.

Members must also review any changes to an entry before deleting it.
If the entry has already been deleted, Tabacus informs the member and prevents further edits.

Changes to other entries do not interrupt an edit.
This can leave a preview out of date.
For example, if another member revises a [named split](splits.md#changes) before an expense is saved, the resulting shares may differ from those [shown in the form](expenses.md#expense-date).

We accept this limitation because we expect simultaneous edits to related entries to be rare.
All validation rules still apply when saving.

## Deleting an entry

The *Delete* action applies to the selected entry.
When two members [record the same payment](payments.md#duplicates), either copy can be removed.
