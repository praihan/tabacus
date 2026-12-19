---
scope: Transfers between members
---
# Payments

A **payment** records money transferred between members of a group.
A merchant charge belongs on an [expense](expenses.md).
A reimbursement between members is a payment and can cover several expenses in that group.

## Rules for payments

### Recording

Members record a payment once money changes hands.
The payment date is the day of the transfer.
The entry records the actual sender, recipient and amount intended for [this group](groups.md#membership), even when they differ from a [settlement suggestion](settlement.md).

Any member may record a payment, including a transfer between two other members or [NPCs](groups.md#identity).
The [edit history](ledger.md#history) identifies the member who recorded it.

The sender and recipient must be distinct members of the group.
The amount must be a positive number of whole cents.
A [rejected payment](../scenarios/payments/test_rejections.py) leaves balances and edit history unchanged.

A correction to an expense or split preserves the amount of each recorded payment.
The transfer has already taken place, so the revised obligation appears in the [balance](balances.md#corrections).

### Amounts

Only the amount intended for the group counts toward its balances.
A partial payment leaves the remainder due.
An intentional overpayment leaves the sender with a credit in the same group.

> [!example]- A $20 transfer against an $18 balance
> Jo owes Maya $18 in a two-person Circle.
> Jo sends $20.
>
> - If the entire transfer counts toward the Circle, Jo has $2 to collect.
> - If Jo meant “keep the change,” the amount applied to the Circle is $18.
>   Both members are settled.
>
> See the [partial payment and overpayment scenarios](../scenarios/payments/test_amounts.py).

### Duplicates

Each payment has a unique ID within its group.
Tabacus rejects a retry with the same payment ID.
Matching dates, parties and amounts alone cannot establish that two entries describe the same transfer.

Two entries with distinct IDs both count.
If they describe a single transfer, either entry can be [deleted](ledger.md#deletions).
The history preserves the correction.

> [!example]- One transfer recorded twice
> Jo sends Maya $20 once.
> Both record the payment under separate IDs.
> Deleting either copy leaves one $20 payment in the ledger.
>
> In the [two-transfer story](../scenarios/payments/test_recording.py), Jo sends Maya $20 twice on the same day.
> Both entries count toward the $40 due.
