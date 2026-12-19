---
scope: Suggested payments and tie-breaking
---

# Settlement

A **suggested payment** specifies a sender, a recipient and an amount that would help settle the group’s debts.
A **settlement plan** is a set of suggested payments that would bring every [member balance](balances.md) in a group to zero.

The plan settles the group’s net debts, so a suggested recipient may have paid for a different [expense](expenses.md) from the one that gave rise to the sender’s debt.

## Rules for settlement

### Plans

Tabacus chooses a plan that settles the group in the fewest payments.
Each candidate plan starts from the group’s [current balances](balances.md#calculation).

Tabacus builds each candidate plan one suggested payment at a time.

1. Choose a sender with a remaining [debt](balances.md#calculation) and a recipient with a remaining [credit](balances.md#calculation).
2. Set the suggested amount to the smaller of the debt and the credit.
3. Subtract that amount from both the debt and the credit.
   Repeat until all balances are zero.

Each step brings at least one remaining balance in the candidate plan to zero.
A member whose balance starts at zero has no suggested payments to send or receive.

> [!example]- A $30 debt and a $20 credit
> Jo owes $30 and Maya can collect $20.
> A plan that pairs them first suggests that Jo pay Maya $20.
> That settles Maya and leaves Jo with $10 to pay another member.

Members may make the suggested payments in [any order](../scenarios/settlement/test_payment_order.py).
The [payment](payments.md) records the actual sender, recipient and [applied amount](payments.md#recording), even when they differ from the suggestion.

> [!example]- One payment settles a chain of debts
> Jo owes Maya $30 for a cabin.
> Leo owes Jo $30 for a rental car.
> Jo’s Trip balance is zero.
> Tabacus suggests Leo pay Maya $30.
>
> If Leo pays Jo instead, the group records that transfer.
> Leo is then settled and Jo owes Maya $30.

### Ties

When several plans have the minimum payment count, Tabacus compares their complete lists of suggested payments.
The comparison order has no bearing on the order in which members may pay.

1. Sort each plan’s suggested payments by sender ID, then recipient ID, then amount in cents, all ascending.
   Both IDs are [group-member IDs](groups.md#identity).
2. Compare the sorted lists from the top, using the same field order.
   At the first difference, the plan with the lower value wins.

> [!example]- Two equally short plans
> Ana (ID 1) and Jo (ID 8) each owe $20.
> Maya (ID 2) and Leo (ID 5) can each collect $20.
> Either pairing settles the group in two payments.
>
> | Plan | First suggested payment | Second suggested payment |
> | --- | --- | --- |
> | A | Ana pays Maya $20 | Jo pays Leo $20 |
> | B | Ana pays Leo $20 | Jo pays Maya $20 |
>
> Ana is the first sender in both plans.
> The first difference is the recipient ID.
> Maya’s ID is lower, so Tabacus chooses plan A.

### Recipients

**The same balances and group-member IDs always produce the same settlement plan.**
Giving an earlier suggested payment priority in a tie would make the result depend on how the group reached those balances.

> [!note] A suggested recipient can change while the debt stays the same
> Another member’s [partial payment](payments.md#amounts) can change which plans tie for the fewest payments.
> In the [coffee and lunch story](../scenarios/settlement/test_plans.py), Bo’s payment changes Ana’s suggested recipient from Dev to Cy.
> Ana still owes $10.
