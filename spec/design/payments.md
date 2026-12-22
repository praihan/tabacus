---
scope: Transfers, recording payments, debt forgiveness, settling across groups, applied amounts and overpayments
---
# Payments

A **payment** is a [ledger entry](ledger.md) that counts an amount as paid by one [member](groups.md#membership) to another within a group.

A **transfer** is the movement of money from one member to another.

For an **ordinary payment**, the sender and recipient agree on the amount to count as paid, even if no money changes hands.
**Debt forgiveness** is a payment in which one member gives up [credit](balances.md#settlement-status) to reduce another member’s debt without requiring that member’s agreement.

A merchant charge belongs on an [expense](expenses.md).
Members can record a reimbursement covering several expenses in the group as a single payment.

## Rules for payments

### Recording

Members record an ordinary payment when money changes hands or when they agree to count an amount as paid.

The **applied amount** is how much a payment changes the sender’s and recipient’s [balances](balances.md#calculation).
The entry records the sender, recipient and applied amount, even when they differ from a [suggested payment](settlement.md).
Each payment belongs to one group, even when [one transfer covers several groups](#settling-across-groups).

| Payment | Who determines the applied amount | Payment date |
| --- | --- | --- |
| Ordinary payment | The sender and recipient agree on the amount. | The calendar day the transfer took place or the agreement took effect. |
| Debt forgiveness | The member giving up credit chooses the amount within the [forgiveness limit](#debt-forgiveness). | The calendar day the debt was forgiven. |

Any [group member with a linked account](ledger.md#who-can-change-the-ledger) may record a payment, including one between two other members.
The [edit history](ledger.md#history) identifies who recorded the payment.

The sender and recipient must be distinct members of the group.
Either or both can be [NPCs](groups.md#members-without-linked-accounts).
The applied amount must be a positive number of whole cents.
A rejected payment leaves balances and edit history unchanged.

[Correcting an expense or split](balances.md#corrections) leaves the applied amount unchanged.

### Amounts

Only the applied amount affects the members’ [balances](balances.md#calculation).
For a payment toward a debt, Tabacus compares the applied amount with the sender’s total debt in this group immediately before the payment is recorded.

| Applied amount | Payment | Sender’s balance afterward |
| --- | --- | --- |
| Less than the debt | Partial payment | Still owes the difference |
| Equal to the debt | Payment in full | [Settled](balances.md#settlement-status) |
| More than the debt | Overpayment | The debt becomes a credit for the excess |

A [settlement plan](settlement.md) may suggest that the sender pay several recipients.
**A payment can exceed the suggestion for one recipient and still be a partial payment.**
The recipient’s credit can turn into a debt even while the sender still owes money.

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

### Paying together

When members pay together, they may record separate payments according to how much they agree each member paid.

> [!example]- Paying from a joint account
> Maya pays $180 for groceries shared equally with Jo and Sam.
> Jo sends Maya $120 from a joint account she shares with Sam.
>
> Jo and Sam agree that each paid $60.
> Maya records two payments of $60, one from Jo and one from Sam.
> All three members are settled.

### Settling across groups

Members may agree to settle debts across groups.
They record a separate payment in each group for the amount they agree to count there.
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

### Debt forgiveness

Because members give up their own [credit](balances.md#settlement-status), they may forgive a debt without the agreement of the member who owes it.
Any [group member with a linked account](ledger.md#who-can-change-the-ledger) may record that decision, including on behalf of an [NPC](groups.md#members-without-linked-accounts).

**Tabacus rejects forgiveness above the smaller of the debtor’s debt and the forgiving member’s credit in the group.**
It uses both balances immediately before recording the payment, even when the decision was made earlier.
This prevents forgiveness from turning a debt into a credit or a credit into a debt.

Forgiving a debt records a payment from the member who owes the amount to the member forgiving it.
The payment is marked as forgiveness and affects balances in the same way as any other payment.

**Forgiveness applies to a fixed amount.**
A later correction to an expense or split can [reopen either member’s balance](balances.md#corrections).

> [!example]- Correcting a bill after forgiving a debt
> Ana pays $21 for lunch with Bo.
> They split the bill equally.
> Bo sends Ana $10, and Ana forgives the remaining 50¢.
>
> Ana later corrects the bill to $20.
> Bo’s share falls to $10.
> His $10 payment and the forgiven 50¢ still count.
> Ana now owes Bo 50¢.
>
> Had Ana waited until after the correction to record the forgiveness, Tabacus would have rejected it.
> Bo no longer owed anything.

### Corrections

Members may correct any combination of sender, recipient, applied amount, payment date, kind and note in a single [edit](ledger.md#edits).
They can change an ordinary payment to forgiveness or vice versa.
The revised payment replaces the previous one in balance calculations.
Other payments keep their applied amounts.

If the result is forgiveness and the amount, parties or kind change, Tabacus checks the [forgiveness limit](#debt-forgiveness) against current balances excluding the payment being corrected.
This avoids counting the original payment against its own replacement.
Changing only the date or note leaves the accepted amount intact, even if balances have since changed.

> [!example]- Correcting the amount forgiven
> Bo owes Ana $50. Ana records $40 of forgiveness, leaving $10 due.
> She meant to forgive $45.
> Excluding the original entry restores the $50 debt for the check, so the correction succeeds and Bo owes $5.

### Duplicates

Within a group, the [ledger](ledger.md#entry-identity) rejects a second payment with the same payment ID.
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

## Recording payments

> [!abstract] Expected usage
> Members typically consult their [suggested payments](settlement.md), transfer money through an external payment service and promptly record each transfer in Tabacus.
> Most transfers are effectively instantaneous.
>
> Members generally intend to settle their entire [debt](balances.md#settlement-status) and transfer the suggested amount to each recipient.
> Deliberately leaving part of a debt for later, rounding the suggested amount, sending a test transfer or choosing a different recipient is uncommon.
>
> Members routinely coordinate transfers outside Tabacus.
> Two [NPCs](groups.md#members-without-linked-accounts) may transfer money directly between themselves and notify a member with a linked account, who records the payment on their behalf.
> An instantaneous transfer may therefore remain unrecorded for some time.

### Design priorities

Recording a payment should be straightforward, including when the member recording it is neither the sender nor the recipient.

Members remain responsible for coordinating external transfers.
Enforcing when members transfer money or record payments falls outside the intended scope of Tabacus.

### Ordinary payments

Members use *Record payment* for amounts they agree to count as paid, including advances for future expenses.

Members may include a note explaining the payment.
This can be particularly useful when the agreed amount differs from the amount transferred or when no money changed hands.

### Future payment dates

If the payment date is later than the recording member’s local date, Tabacus warns them that the date is in the future.

The member can still record the payment.
A transfer may have already taken place in a time zone where it is the following day.

### Forgive debt

With *Forgive debt*, a member gives up some or all of their [credit](balances.md#settlement-status) to reduce another member’s debt in the group.
The [settlement plan](settlement.md#plans) need not pair the two members.

The [forgiveness limit](#debt-forgiveness) depends on both members’ current balances.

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
