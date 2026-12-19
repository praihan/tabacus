---
scope: Amounts owed and due
---
# Balances

A member’s **balance** shows how much they owe or can collect in [one group](groups.md#membership).
A positive balance represents a credit, a negative balance represents a debt and a zero balance means the member is settled.
The [settlement plan](settlement.md) suggests who could pay whom.

## Rules for balances

### Calculation

Each member starts with a zero balance.
For each expense, Tabacus adds the member’s [net contribution](expenses.md#recording) and subtracts their [share](expenses.md).
For each [payment](payments.md), Tabacus adds the [applied amount](payments.md#recording) to the sender’s balance and subtracts it from the recipient’s balance.
All four totals come from the group’s [current ledger entries](ledger.md).

$$
\begin{aligned}
\text{Balance} ={}& \text{net contributions} - \text{shares} \\
                  &+ \text{payments sent} - \text{payments received}
\end{aligned}
$$

| Balance | Meaning |
| --- | --- |
| Positive | The member’s credit is the amount they can collect in this group. |
| Zero | The member is settled in this group. |
| Negative | The member’s debt is the amount they owe in this group, equal to the absolute value of the balance. |

An [overpayment](payments.md#amounts) turns the sender’s debt into a credit.
The recipient’s credit can turn into a debt even when the sender still owes money.

### Corrections

Correcting an expense or split can reopen a settled balance.
Tabacus recalculates the affected net contributions and shares while preserving the applied amounts of all recorded payments.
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
> | Balance | $0 | −$100 |
>
> Jo now owes $100.
> The [accepted rent story](../scenarios/splits/test_corrections.py) checks both the revised shares and the original payment.

## Breakdown

Members can open the full breakdown of their balance to see how expenses and payments contribute to the total.
