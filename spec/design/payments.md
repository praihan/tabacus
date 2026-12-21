---
scope: Transfers, recording payments, debt forgiveness, settling across groups, applied amounts and overpayments
---
# Payments

A **payment** is a [ledger entry](ledger.md) recording an amount that two [members](groups.md#membership) agree to count as paid by one member to the other within a group.

Payments typically involve a **transfer**, where money changes hands between members.
Members may also agree to settle an amount without exchanging money.

A merchant charge belongs on an [expense](expenses.md).
Members can record a reimbursement covering several expenses in the group as a single payment.

## Recording payments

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

### Record payment

Members use *Record payment* to record an amount they have settled between themselves.

Members may include a note explaining the payment.
This can be particularly useful when the agreed amount differs from the amount transferred or when no money changed hands.

### Forgive debt

Members use *Forgive debt* to give up all or part of an amount they can collect from another member.

Tabacus limits the amount to the smaller of what the other member owes and what the forgiving member can collect in the group.
This prevents either member’s balance from changing direction as a result of forgiveness.

### Payment history

The payment history and [balance breakdowns](balances.md#breakdown) distinguish ordinary payments from forgiven amounts.

> [!example]- How a lunch was settled
> Bo owes Ana $10.50.
> He sends her $10, and Ana forgives the remaining 50¢.
>
> | Activity | Amount |
> | --- | ---: |
> | Bo paid Ana | $10.00 |
> | Ana forgave Bo’s debt | $0.50 |
>
> Both members are settled.

### Future payment dates

If the payment date is later than the recording member’s local date, Tabacus warns them that the date is in the future.

The member can still record the payment.
A transfer may have already taken place in a time zone where it is the following day.

## Rules for payments

### Recording

Members record a payment when money changes hands or when they agree to count an amount as paid.
The payment date is the calendar day the transfer took place or the agreement took effect.

The **applied amount** is the amount the members agree to count toward the group’s balances.
The entry records the sender, recipient and applied amount, even when they differ from a [suggested payment](settlement.md).

When members pay together, they may record separate payments according to how much they agree each member paid.

> [!example]- Paying from a joint account
> Maya pays $180 for groceries shared equally with Jo and Sam.
> Jo sends Maya $120 from a joint account she shares with Sam.
>
> Jo and Sam agree that each paid $60.
> Maya records two payments of $60, one from Jo and one from Sam.
> All three members are settled.

Members may also agree to settle obligations across groups.
They record a separate payment in each group for the amount they agree to count toward that group.
Each group continues to [settle independently](groups.md#group-independence).

> [!example]- One transfer covers two Circles
> Jo owes Maya $60 in *Home* and $40 in *Studio*.
> Jo sends Maya $100.
>
> They record a $60 payment in *Home* and a $40 payment in *Studio*.
> Both Circles are settled.

> [!example]- Offsetting debts across Circles
> Jo owes Maya $80 in *Home*.
> Maya owes Jo $60 in *Studio*.
>
> They agree that Jo will send Maya the $20 difference to settle both debts.
> Once Jo sends the money, they record the following payments.
>
> | Circle | Sender | Recipient | Applied amount |
> | --- | --- | --- | ---: |
> | Home | Jo | Maya | $80 |
> | Studio | Maya | Jo | $60 |
>
> Both Circles are settled.
> Correcting either payment leaves the other Circle unchanged.

Any group member with a linked account may record a payment, including one between two other members.
The [edit history](ledger.md#history) identifies who recorded the payment.

The sender and recipient must be distinct members of the group.
Either or both can be [NPCs](groups.md#membership).
The applied amount must be a positive number of whole cents.
A rejected payment leaves balances and edit history unchanged.

A correction to an expense or split preserves the applied amount of each recorded payment.
Any resulting difference appears in the members’ [balances](balances.md#corrections).

### Debt forgiveness

Forgiving a debt records a payment from the member who owes the amount to the member forgiving it.
The payment is marked as forgiveness and affects balances in the same way as any other payment.

**Forgiveness applies to a fixed amount.**
A later correction to an expense or split can reopen either member’s balance.

> [!example]- Correcting a bill after forgiving a debt
> Ana pays $21 for lunch with Bo.
> They split the bill equally.
> Bo sends Ana $10, and Ana forgives the remaining 50¢.
>
> Ana later corrects the bill to $20.
> Bo’s share falls to $10.
> His $10 payment and the forgiven 50¢ still count.
> Ana now owes Bo 50¢.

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
Matching dates, parties and amounts alone cannot establish that two entries describe the same payment.

Two entries with distinct IDs both count.
If they record the same payment twice, either entry can be [deleted](ledger.md#deletions).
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
