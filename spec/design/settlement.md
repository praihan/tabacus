---
scope: Settlement behavior, suggested payments and tie-breaking
---

# Settlement

A **suggested payment** specifies a sender, a recipient and an amount that would help settle the group’s debts.
A **settlement plan** is a set of suggested payments that would bring every [member balance](balances.md) in a group to zero.

The plan settles the group’s net debts, so a suggested recipient may have paid for a different [expense](expenses.md) from the one that gave rise to the sender’s debt.

## Settlement behavior

> [!abstract] Expected usage · Circles
> Members typically accumulate [expenses](expenses.md) and settle considerably less frequently than they record expenses.
> Outstanding [balances](balances.md) are normal and may persist indefinitely.
>
> - Couples may maintain a running balance and settle only substantial discrepancies.
> - Roommates may settle monthly, following recurring household expenses.
> - Friends may settle sporadically, allowing subsequent expenses to offset existing debts.
> - Groups formed around a single event may settle shortly afterward.
>
> Accurate payment records are particularly important in ongoing Circles because outstanding balances carry forward into future activity.

> [!abstract] Expected usage · Trips
> Members generally defer settlement until most expenses have been recorded.
> An organizer typically announces that the expenses are complete, after which members settle independently, sometimes several days apart.
>
> Members generally trust Tabacus’s suggested payments, including suggestions to reimburse someone who paid for an unrelated expense.
> Most consult their current suggestions in the app.
> Others, particularly [NPCs](groups.md#membership), may follow a screenshot of the settlement plan or instructions shared by an organizer.
>
> Once the transfers are complete, members may attach less importance to recording every payment if they expect no further activity in the Trip.

### Late expenses and corrections

> [!abstract] Expected usage
> Members sometimes discover forgotten expenses or [correct earlier entries](ledger.md#edits) after settlement has begun.
>
> Members typically record substantial late expenses when discovered, complete the transfers suggested by the original settlement plan and then settle any remaining balances.
> They may resolve minor expenses informally outside Tabacus.
>
> Members may also agree to forgive insignificant outstanding amounts and find it frustrating when Tabacus continues to show them as unsettled.

### Design priorities

Settlement should accommodate members acting independently over time, including those following a previously shared settlement plan.

Forgotten expenses, [delays in recording transfers](payments.md) and corrections after settlement deserve particular consideration.
These situations can arise during ordinary use, even when members follow the suggested payments faithfully.

Complicated interactions between simultaneous edits, deliberately partial payments and delayed external transfers warrant less weight in design tradeoffs given their expected infrequency.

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

Members may make the suggested payments in any order.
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
>
> Dev covers Ana’s $10 coffee and Cy covers Bo’s $20 lunch.
> Tabacus suggests that Ana pay Dev $10 and Bo pay Cy $20.
>
> Bo pays Cy $10.
> Both senders now owe $10 and both recipients can collect $10.
> Either pairing settles the group in two payments.
>
> Ana has the lower sender ID and Cy has the lower recipient ID.
> The [tie-break](#ties) now pairs Ana with Cy.
> Ana still owes $10.
