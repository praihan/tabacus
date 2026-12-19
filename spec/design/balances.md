---
scope: Amounts owed and due
---
# Balances

A **balance** measures a member’s net debt or credit in [one group](groups.md#membership).
The balance determines how much remains to settle.
The [settlement plan](settlement.md) suggests who could pay whom.

## Rules for balances

### Calculation

Each member starts with a zero balance.
Tabacus adds the member’s [net contributions](expenses.md#recording) to expenses, subtracts their [shares](splits.md#methods), adds [payments](payments.md#recording) they sent and subtracts payments they received.
All four totals come from the group’s [current ledger entries](ledger.md).

$$
\begin{aligned}
\text{Balance} ={}& \text{net contributions} - \text{shares} \\
                  &+ \text{payments sent} - \text{payments received}
\end{aligned}
$$

| Balance | Meaning |
| --- | --- |
| Positive | The member can collect that amount. |
| Zero | The member is **settled** in this group. |
| Negative | The member owes the absolute value of the balance. |

A payment increases the sender’s balance and decreases the recipient’s balance by the amount applied to the group.
Either balance can cross zero, as it does with an [overpayment](payments.md#amounts).

### Corrections

Correcting an expense or split can reopen a settled balance.
Tabacus recalculates the affected contributions and shares while preserving the amounts of all payments already applied to the group.
A correction can leave a member with money to pay or [money to collect](expenses.md#refunds).

> [!example]- Correcting settled rent leaves $100 due
> Maya pays $1,000 rent.
> Jo pays Maya her $400 share and both settle up.
> A correction increases Jo’s share to $500.
>
> | Jo’s balance | Before | After |
> | --- | ---: | ---: |
> | Net contribution | $0 | $0 |
> | Less share of rent | −$400 | −$500 |
> | Plus payment sent | +$400 | +$400 |
> | **Balance** | **$0** | **−$100** |
>
> Jo now owes $100.
> The [accepted rent story](../scenarios/splits/test_corrections.py) checks both the revised shares and the original payment.

## Breakdown

Members can open the full breakdown of their balance to see how expenses and payments contribute to the total.
