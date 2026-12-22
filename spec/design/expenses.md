---
scope: Charges, contributions, shares and refunds
---
# Expenses

An **expense** records all or part of a merchant charge and how the group divides its cost.

The **final cost** is the amount the group divides among participants after accounting for any [recorded refunds](#recording-a-refund).

A member’s **contribution** is what they paid the merchant minus any refunds they received for that expense.
A member’s **share** is the portion of the final cost allocated to them by the [split](splits.md).

## Rules for expenses

### Recording

Each expense belongs to [one group](groups.md#group-independence) and records a date, the final cost, [contributions](#payers-and-contributions) and a [split](splits.md).
The final cost, contributions and allocated shares are in whole cents.
The final cost must be zero or greater.

The expense date is the calendar day the group assigns to the expense for accounting purposes.
For a named split, this date determines [which definition applies](splits.md#dates).

Members may record a single merchant charge as several expenses, each with its own date, contributions and split.

> [!example]- A studio rental spanning multiple agreements
> Maya pays $600 to rent a studio for ten days at $60 a day.
> Maya uses it alone for three days, Jo for two days and they share the remaining five.
>
> They can record a single expense with a [one-off split](splits.md#agreements) assigning $330 to Maya and $270 to Jo.
>
> Alternatively, they can record three expenses using their named *Studio* split.
>
> | Expense date | Amount | Agreement |
> | --- | ---: | --- |
> | October 1 | $180 | Maya alone |
> | October 4 | $120 | Jo alone |
> | October 6 | $300 | Shared equally |
>
> Both approaches give the same shares.
> Only the expenses using *Studio* are affected by [subsequent corrections](splits.md#changes) to that agreement.

### Payers and contributions

A **payer** is a member designated to cover all or part of the merchant charge.

A member can pay the entire charge without participating in the split.
A member can also participate without paying the merchant.

A contribution can be positive, zero or negative.
A negative contribution means the member received more from the merchant than they paid.

**Every expense requires at least one recorded contribution, even when the final cost is zero.**
Contributions must add up to the final cost.

### Corrections

**A correction can be saved only when contributions and shares each total the final cost.**

Members with zero or negative recorded contributions still count as contributors.

| Recorded contributions | When only the final cost changes |
| --- | --- |
| One member | That member automatically covers the revised cost. |
| Multiple members | Each contribution stays fixed until edited. Members must revise the amounts to add up to the new final cost. |

If members keep the same split, its method determines how shares change.

| Split | When the final cost changes |
| --- | --- |
| [*Equal*, *By shares* or *By percentage*](splits.md#proportional-splits) | Tabacus recalculates shares using the agreed proportions. |
| [*By exact amount*](splits.md#exact-amounts) | Members must revise the amounts in the one-off split to add up to the new final cost. |

Members can replace the split as part of the same correction.
This changes only the edited expense, so other expenses using the same named split keep their shares.

When several members have recorded contributions, the revised cost alone cannot tell Tabacus whose contribution changed.
Members must account for the difference even when Tabacus recalculates the shares automatically.

> [!example]- A parking charge increases from $80 to $90
> Jo pays $60 and Maya pays $20.
> Maya and Leo split the cost equally.
> Jo is owed $60, Maya owes $20 and Leo owes $40.
>
> At $90, Maya’s and Leo’s shares rise to $45 each.
> The editor must still assign the extra $10 to the payer or payers who covered it.

#### Changing the expense date

Members may move an expense to another date, even after settlement.
Changing the date alone preserves the final cost, contributions and chosen split.

- A one-off split keeps its participants and shares.
- A named split uses the [definition in effect on the new date](splits.md#dates).
  If none applies, members must choose another valid split or date before saving.

Only the moved expense is recalculated.
[Recorded payments still count](ledger.md#edits).

## Expense form

### Expense date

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

Members can [move an expense to another date](#changing-the-expense-date) directly from the ledger.

- If everyone’s shares stay the same, the move takes effect immediately.
- If shares change, Tabacus shows the revised shares and balance changes before members confirm the move.
- If the chosen split is unavailable on the new date, Tabacus explains why and lets members choose another split or date.

### Default split

The form preselects the group’s [default named split](splits.md#agreements) if it has a definition in effect on the expense date.
If the group has no default or the default has no applicable definition, the form starts on *One-off*.

All other named splits valid on the expense date remain available.
Members may choose a different split before saving.

### Recording a refund

A **refund** is money or other value a merchant returns to a member.
Members record a refund by editing the original expense to specify the amount returned and the member who received it.

Tabacus reduces the final cost by the amount returned and reduces the recipient’s contribution by the same amount.
The recipient’s contribution can become negative even if they originally paid nothing.

Tabacus recalculates [proportional shares](splits.md#proportional-splits) automatically.
To keep an [exact split](splits.md#exact-amounts), members must revise the amounts to match the reduced cost.

Members can review the revised shares and change the split before saving.
If the expense uses a named split, members can switch to a [one-off split](splits.md#agreements) without affecting other expenses.

> [!example]- Returning one jacket
> Maya buys two $150 jackets, one for herself and one for Jo.
> They use their equal *Household* split.
>
> Jo returns her jacket and the store refunds Maya $150.
> The revised shares are $75 each.
>
> Since Maya kept the remaining jacket, she switches to a one-off split and assigns the entire $150 to herself.
> Other expenses using *Household* remain unchanged.

Even a full refund can change who owes whom.
The final cost is zero, but the group still needs to account for who received the refund.

> [!example]- A full refund goes to one member
> Maya and Leo each pay $10 for bowling.
> The alley returns $20 to Maya.
> The final cost and both shares are zero.
>
> | Member | Paid | Refund received | Contribution |
> | --- | ---: | ---: | ---: |
> | Maya | $10 | $20 | −$10 |
> | Leo | $10 | $0 | +$10 |
>
> Maya owes Leo $10.
> When Maya sends Leo $10, the group records the [transfer as a payment](payments.md).

Recorded payments still count after a refund, so a previously settled member may now have [money to collect](balances.md#corrections).

> [!example]- A refund after settlement reverses the debt
> Maya pays $100 for a cabin shared equally with Jo.
> Jo pays Maya $50.
> The host then refunds Maya $20.
> The revised cost is $80, so Jo’s share falls to $40.
> Jo’s $50 payment still counts.
> Maya now owes Jo $10.

When a merchant returns value in another form, such as store credit, members agree on how much counts as a refund and when to record it.
Store credit may be worth less to a member if it expires or they have limited opportunities to use it.

> [!example]- Using store credit
> Maya buys $100 of supplies for Jo, who reimburses her in full.
> Jo returns some supplies and the shop gives Maya $60 in store credit.
>
> They agree to record the refund when Maya uses the credit.
>
> Maya later uses the credit toward an $80 purchase they share equally, paying the remaining $20 by card.
> They record a $60 refund to Maya on the original expense and an $80 expense paid by Maya.
>
> Jo’s $40 share of the new purchase leaves **Maya owing Jo $20.**
