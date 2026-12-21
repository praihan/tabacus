---
scope: Charges, contributions, shares and refunds
---
# Expenses

An **expense** records a merchant charge and how the group divides its cost.

A member’s **contribution** is the amount they paid the merchant before any refunds.
A member’s **share** is the portion of an expense’s [final cost](#recording) allocated to them by the [split](splits.md).

A member can pay the entire charge without participating in the split.
A member can also participate in the split without paying the merchant.

## Rules for expenses

### Recording

Each expense belongs to [one group](groups.md#membership) and records the expense date, merchant charge, contributions and split.
The expense date is the calendar day the group assigns to the expense for accounting purposes.
It determines [which definition of a named split applies](splits.md#dates).

A **payer** is a member designated to cover all or part of the merchant charge.
The payers’ contributions must add up to the charge.
A payer may cover the expense for other members without participating in the split.

A payer’s contribution can be zero, as on a zero-cost expense.
If the expense has a sole payer, that member automatically covers any [later increase in the charge](#corrections).

A refund is money the merchant returns to a member.
Members record a refund by editing the original expense to specify the amount returned and the member who received it.

| Amount | Meaning | Constraint |
| --- | --- | --- |
| Merchant charge | Amount the merchant charged before refunds | Must be zero or greater |
| **Final cost** | Merchant charge minus all refunds | Must be zero or greater |
| **Net contribution** | A member’s contribution minus refunds that member received | May be negative |

A refund can change who owes whom even when it reduces the final cost to zero.
The group still needs to account for which member received the money.

> [!example]- A full refund goes to one member
> Maya and Leo each pay $10 for bowling.
> The alley returns $20 to Maya.
> The final cost and both shares are zero.
>
> | Member | Contribution | Refund received | Net contribution |
> | --- | ---: | ---: | ---: |
> | Maya | $10 | $20 | −$10 |
> | Leo | $10 | $0 | +$10 |
>
> Maya owes Leo $10.
> When Maya sends Leo $10, the group records the [transfer as a payment](payments.md).

### Corrections

**A correction can be saved only when net contributions and shares each total the final cost.**
The choice of payers determines how a charge correction affects contributions.
The split determines how a change in final cost affects shares.

| Choice | What the expense keeps | When the amount changes |
| --- | --- | --- |
| One payer | The designated payer | The payer automatically covers the full revised charge before refunds. |
| Multiple payers | Each payer’s exact contribution | The revised contributions must add up to the revised charge. |
| *Equal*, *By shares* or *By percentage* | The participants and their proportions | Tabacus recalculates each share of the final cost. |
| *By exact amount* | A [one-off split](splits.md#agreements) with a specific amount per participant | The revised shares must add up to the final cost. |

For multiple payers, the revised charge alone gives no indication of which member paid the difference.
The correction must account for it even when the [shares can be recalculated](splits.md#methods) automatically.

> [!example]- A parking charge increases from $80 to $90
> Jo pays $60 and Maya pays $20.
> Maya and Leo split the cost equally.
> Jo is owed $60, Maya owes $20 and Leo owes $40.
>
> At $90, Maya’s and Leo’s shares rise to $45 each.
> The editor must still assign the extra $10 to the payer or payers who covered it.

### Refunds

A refund after settlement changes the expense while preserving [recorded payments](payments.md#recording).
The correction can leave a previously settled member with [money to collect](balances.md#corrections).

> [!example]- A refund after settlement reverses the debt
> Maya pays $100 for a cabin shared equally with Jo.
> Jo pays Maya $50.
> The host then refunds Maya $20.
> The revised cost is $80, so Jo’s share falls to $40.
> Jo’s $50 payment still counts.
> Maya now owes Jo $10.

## Form

### Date

In both Circles and Trips, the [expense date](#recording) defaults to the local date of the member entering the expense.

Members may [choose a different date](ledger.md#dates).
The form shows the applicable split and each member’s share before saving.
Changing the date updates the displayed shares if a different [split definition](splits.md#dates) applies.

**Once saved, the expense date is the same for all members, regardless of their time zone.**

> [!example]- Recording rent while travelling
> Jo enters a rent expense on November 1 while travelling.
> At home, it is still October 31.
>
> The expense date defaults to November 1.
> If the rent belongs to October, Jo can select October 31 to apply October’s rent agreement.

### Default

The form preselects the group’s [default named split](splits.md#agreements) if it has a definition in effect on the expense date.
If the group has no default or the default has no applicable definition, the form starts on *One-off*.

All other named splits valid on the expense date remain available.
Members may choose a different split before saving.
