---
scope: Transfers, recording payments, applied amounts and overpayments
---
# Payments

In a **transfer**, money changes hands between two [group members](groups.md#membership).
A **payment** is a [ledger entry](ledger.md) recording how much of a transfer counts toward one group.

A merchant charge belongs on an [expense](expenses.md).
Members can record a reimbursement covering several expenses in the group as a single payment.

## Recording transfers

> [!abstract] Expected usage
> Members typically consult their [suggested payments](settlement.md), transfer money through an external payment service and promptly record each transfer in Tabacus.
> Most transfers are effectively instantaneous.
>
> Members generally intend to settle their entire [debt](balances.md#calculation) and transfer the suggested amount to each recipient.
> Deliberately leaving part of a debt for later, rounding the suggested amount, sending a test transfer or choosing a different recipient is uncommon.
>
> Members routinely coordinate transfers outside Tabacus.
> Two [NPCs](groups.md#membership) may transfer money directly between themselves and notify a member with a linked account, who records the payment on their behalf.
> An instantaneous transfer may therefore remain unrecorded for some time.

### Design priorities

Recording a payment should be straightforward, including when the member recording it is neither the sender nor the recipient.

Members remain responsible for coordinating external transfers.
Enforcing when members transfer money or record payments falls outside the intended scope of Tabacus.

## Rules for payments

### Recording

Members record a payment once money changes hands.
The payment date is the calendar day the money changed hands.
The **applied amount** is the portion of a transfer that members intend to count toward a particular group’s balances.
The entry records the actual sender, recipient and applied amount, even when they differ from a [suggested payment](settlement.md).

When members pay together, they may record separate payments according to how much they agree each member paid.

> [!example]- Paying from a joint account
> Maya pays $180 for groceries shared equally with Jo and Sam.
> Jo sends Maya $120 from a joint account she shares with Sam.
>
> Jo and Sam agree that each paid $60.
> Maya records two payments of $60, one from Jo and one from Sam.
> All three members are settled.

Any group member with a linked account may record a payment, including one between two other members.
The [edit history](ledger.md#history) identifies who recorded the payment.

The sender and recipient must be distinct members of the group.
Either or both can be [NPCs](groups.md#membership).
The applied amount must be a positive number of whole cents.
A rejected payment leaves balances and edit history unchanged.

A correction to an expense or split preserves the applied amount of each recorded payment.
The transfer has already taken place, so the revised obligation appears in the [balance](balances.md#corrections).

### Amounts

Only the applied amount affects the members’ [balances](balances.md#calculation).
For a member paying toward a debt, Tabacus compares the applied amount with the sender’s total outstanding debt in this group immediately before the payment.

| Payment | Meaning | Consequence |
| --- | --- | --- |
| Partial payment | The applied amount is less than the sender’s total outstanding debt in the group. | The sender still owes the difference. |
| Payment in full | The applied amount equals the sender’s total outstanding debt in the group. | The sender is [settled](balances.md#calculation). |
| Overpayment | The applied amount exceeds the sender’s total outstanding debt in the group. | The sender has a credit for the excess. |

A [settlement plan](settlement.md) may suggest that the sender pay several recipients.
**A payment can exceed the suggestion for one recipient and still be a partial payment.**

> [!example]- Jo sends more than Maya was due
> Jo owes $50 in the group.
> Tabacus suggests that Jo pay Maya $30 and Leo $20.
> Jo sends Maya $35 and records the full amount.
>
> Jo has made a partial payment and still owes $15.
> Maya’s $30 credit has become a $5 debt.
> Leo still has $20 to collect.

> [!example]- A $20 transfer against an $18 balance
> Jo owes Maya $18 in a two-person Circle.
> Jo sends $20.
>
> - If the entire transfer counts toward the Circle, Jo has made an overpayment and has $2 to collect.
> - If Jo meant “keep the change,” the applied amount is $18.
>   This is a payment in full and both members are settled.

### Duplicates

Each payment has a payment ID that uniquely identifies it within its group.
Tabacus rejects a retry with the same payment ID.
Matching dates, parties and amounts alone cannot establish that two entries describe the same transfer.

Two entries with distinct IDs both count.
If they describe a single transfer, either entry can be [deleted](ledger.md#deletions).
The history preserves the correction.

> [!example]- One transfer or two?
> Jo owes Maya $40.
>
> Jo sends Maya $20 once.
> Both record the transfer under separate payment IDs.
> Deleting either copy leaves one $20 payment in the ledger.
> Jo still owes Maya $20.
>
> If Jo sends Maya $20 twice on the same day, both payments count.
> Jo has paid the full $40.
