---
scope: Charges, contributions and refunds
---
# Expenses

An **expense** records a merchant charge and how the group shares its cost.
Contributions describe who paid the merchant.
Shares describe who bears the cost.
A member can pay the entire charge without taking a share.

## Rules for expenses

### Recording

Each expense belongs to [one group](groups.md#membership) and records the bill date, merchant charge, payer amounts and [split](splits.md).
The amounts paid to the merchant must add up to the charge.
A payer may [cover the bill for other members](../scenarios/expenses/test_rounding.py) without participating in the split.

A merchant refund is recorded by editing the original expense.
Each refund specifies the amount returned and the member who received it.

| Amount | Calculation | Constraint |
| --- | --- | --- |
| **Final cost** | Merchant charge minus all refunds | Must be zero or greater |
| **Net contribution** | Amount a member paid the merchant minus refunds that member received | May be negative |

A refund can change who owes whom even when it reduces the final cost to zero.
The group still needs to account for which member received the money.

> [!example]- A full refund goes to one member
> Maya and Leo each pay $10 for bowling.
> The alley returns $20 to Maya.
> The final cost and both shares are zero.
>
> | Member | Paid | Refunded | Net contribution |
> | --- | ---: | ---: | ---: |
> | Maya | $10 | $20 | −$10 |
> | Leo | $10 | $0 | +$10 |
>
> Maya owes Leo $10.
> Her transfer to Leo is a [payment](payments.md).

### Corrections

A correction can be saved only when **net contributions and shares each total the final cost**.
The choice of payers determines how a charge correction affects contributions.
The split determines how a change in final cost affects shares.

| Choice | What the expense keeps | When the amount changes |
| --- | --- | --- |
| One payer | The member who paid the merchant | The payer automatically covers the full revised charge before refunds. |
| Multiple payers | The exact amount each member paid the merchant | The revised amounts must add up to the revised charge. |
| Equal, by shares, or by percentage | The participants and their proportions | Tabacus recalculates each share of the final cost. |
| By exact amount | A one-off split with a specific amount per participant | The revised shares must add up to the final cost. |

For multiple payers, the revised charge alone gives no indication of which member paid the difference.
The correction must account for it even when the [shares can be recalculated](splits.md#methods) automatically.

> [!example]- A parking bill increases from $80 to $90
> Jo pays $60 and Maya pays $20.
> Maya and Leo split the cost equally.
> Jo is owed $60, Maya owes $20 and Leo owes $40.
>
> At $90, Maya’s and Leo’s shares rise to $45 each.
> The editor must still assign the extra $10 to the payer or payers who covered it.
>
> See the [accepted charge corrections](../scenarios/expenses/test_charge_corrections.py).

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

The bill date defaults to the day the expense is entered.
Members may [choose a different date](ledger.md#dates).
The bill date determines [which split definitions apply](splits.md#dates).

### Default

The form preselects the group’s [default named split](splits.md#agreements) if it has a definition in effect on the bill date.
If the group has no default or the default has no applicable definition, the form starts on *One-off*.

All other named splits valid on the bill date remain available.
Members may choose a different split before saving.
