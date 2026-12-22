---
scope: Amounts owed and due, settlement status and corrections
---
# Balances

A member’s **balance** shows how much they owe or can collect in [one group](groups.md#group-independence).
The [settlement plan](settlement.md) suggests who could pay whom.

## Rules for balances

### Calculation

Each member starts with a zero balance.
For each expense, Tabacus adds the member’s [contribution](expenses.md#payers-and-contributions) and subtracts their [share](expenses.md).
For each [payment](payments.md), Tabacus adds the [applied amount](payments.md#recording) to the sender’s balance and subtracts it from the recipient’s balance.
All four totals come from the group’s [current ledger entries](ledger.md).

$$
\begin{aligned}
\text{Balance} ={}& \text{contributions} - \text{shares} \\
                  &+ \text{payments sent} - \text{payments received}
\end{aligned}
$$

### Settlement status

| Balance | Meaning |
| --- | --- |
| Positive (credit) | The member can collect the balance. |
| Zero | The member is settled in this group. |
| Negative (debt) | The member owes the absolute value of the balance. |

A group is settled only when every member’s balance is zero.

### Corrections

When members correct an [expense](expenses.md#corrections) or a [split](splits.md#changes), Tabacus recalculates the affected balances using the revised contributions and shares.
All recorded payments keep their [applied amounts](payments.md#recording), including payments marked as [debt forgiveness](payments.md#debt-forgiveness).

[Correcting a payment](payments.md#corrections) replaces its effect on balances with that of the revised payment.
[Deleting an entry](ledger.md#deletions) removes its effect from the calculation.

**A correction or deletion can reopen a settled balance.**
A previously settled member may now owe money or have [money to collect](expenses.md#recording-a-refund).

> [!example]- Correcting settled rent leaves $100 due
> Maya pays $1,000 rent.
> Jo pays Maya her $400 share and both settle up.
> A correction increases Jo’s share to $500.
>
> | Jo’s balance | Before | After |
> | --- | ---: | ---: |
> | Contribution | $0 | $0 |
> | Less share of rent | −$400 | −$500 |
> | Plus payment sent | +$400 | +$400 |
> | Balance | $0 | −$100 |
>
> Jo now owes $100.

## Breakdown

Members can open the full breakdown of their balance to see how expenses and payments contribute to the total.
