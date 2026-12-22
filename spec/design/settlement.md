---
scope: Settlement behavior, settlement reminders, suggested payments and tie-breaking
---

# Settlement

A **suggested payment** specifies a sender, a recipient and an amount that would help settle the group’s debts.
A **settlement plan** is a set of suggested payments that would bring every [member balance](balances.md#settlement-status) in a group to zero.

The plan settles the group’s net debts.
A member may therefore be asked to pay someone who covered an unrelated [expense](expenses.md).

## Rules for settlement

### Plans

Tabacus builds the plan one payment at a time from the group’s [current balances](balances.md#calculation).
**At each step, Tabacus finds the largest possible payment before choosing the sender and recipient.**

$$
\text{Payment amount} = \min(\text{largest remaining debt},\ \text{largest remaining credit})
$$

<a id="ties"></a>

1. Among members who owe at least this amount, choose the sender with the lowest [group-member ID](groups.md#identity).
2. Among members who can collect at least this amount, choose the recipient with the lowest ID.
3. Subtract the payment amount from the sender’s remaining debt and the recipient’s remaining credit.
4. Repeat with the remaining balances until everyone is settled.

Each suggested payment settles at least one member in the plan.
Members with zero balances have no influence on the plan.

> [!example]+ Building a settlement plan
> Four families share the cost of skating passes.
> Eli and Flo paid for everyone’s tickets.
>
> | Member | Owes | Can collect |
> | --- | ---: | ---: |
> | Ana | $10 | |
> | Bo | $40 | |
> | Cy | $50 | |
> | Dev | $60 | |
> | Eli | | $70 |
> | Flo | | $90 |
>
> The largest debt is $60 and the largest credit is $90.
> The largest possible payment is therefore $60.
>
> Dev is the only member who can send $60.
> Both Eli and Flo can receive it.
> Eli has the lower member ID, so Tabacus suggests Dev pay Eli.
>
> Dev is now settled in the plan and Eli has $10 left to collect.
> Repeating the same process gives the complete plan.
>
> | Step | Sender | Recipient | Amount |
> | --- | --- | --- | ---: |
> | 1 | Dev | Eli | $60 |
> | 2 | Cy | Flo | $50 |
> | 3 | Bo | Flo | $40 |
> | 4 | Ana | Eli | $10 |

The steps determine which payments Tabacus suggests.
Members may make those payments in any order.
Each [recorded payment](payments.md#recording) specifies the sender, recipient and applied amount, even when they differ from the suggestion.

> [!example]- One payment settles a chain of debts
> Jo owes Maya $30 for a cabin.
> Leo owes Jo $30 for a rental car.
> Jo’s Trip balance is zero.
> Tabacus suggests Leo pay Maya $30.
>
> If Leo pays Jo instead, the group records that transfer.
> Leo is then settled and Jo owes Maya $30.

### Stability

**Recording a payment exactly as suggested leaves every other suggestion unchanged.**

The order in which members record the payments makes no difference, provided nothing else changes the balances.
The remaining suggestions stay the same even when a member records just one of several suggested payments.

> [!example]- Paying out of order
> In the skating example, Ana records her $10 payment to Eli first.
> Tabacus still suggests that Dev pay Eli $60, Cy pay Flo $50 and Bo pay Flo $40.

A new expense, a correction or a payment that differs from a suggestion can change the remaining settlement plan.

### Recipients

**The same balances and group-member IDs always produce the same settlement plan.**

Keeping a familiar recipient would make an individual suggestion more stable, but the plan would then depend on payment history.
For [predictability](principles.md#predictability), Tabacus chooses suggested payments independently of how the group reached its current balances.

Paying a different amount can therefore change another member’s suggested recipient.

> [!note] A suggested recipient can change while the debt stays the same
> Dev covers Ana’s $10 coffee and Cy covers Bo’s $20 lunch.
> Tabacus suggests that Ana pay Dev $10 and Bo pay Cy $20.
>
> Bo makes a [partial payment](payments.md#amounts) of $10 to Cy instead.
> Both senders now owe $10 and both recipients can collect $10.
>
> Ana has the lower sender ID and Cy has the lower recipient ID.
> The [tie-break](#plans) now pairs Ana with Cy.
> Ana still owes $10.

## Settlement behavior

> [!abstract] Expected usage · Circles
> Members typically record [expenses](expenses.md) far more often than they settle up.
> Outstanding [balances](balances.md) are normal and may persist indefinitely.
>
> - Couples may maintain a running balance and settle only substantial discrepancies.
> - Roommates may settle monthly, following recurring household expenses.
> - Friends may settle sporadically, allowing subsequent expenses to offset existing debts.
> - Groups formed around a single event may settle shortly afterward.
>
> Accurate payment records matter especially in ongoing Circles because balances carry forward.

> [!abstract] Expected usage · Trips
> Members usually wait until most expenses are in.
> An organizer typically announces when the list is complete.
> Members then settle independently, sometimes several days apart.
>
> Members generally trust the suggestions, even when the recipient paid for an unrelated expense.
> Most consult their current suggestions in the app.
> Others, particularly [NPCs](groups.md#members-without-linked-accounts), may follow a screenshot of the settlement plan or instructions shared by an organizer.
>
> Once transfers are complete, members may care less about recording every payment if they expect no further Trip activity.

### Late expenses and corrections

> [!abstract] Expected usage
> Members sometimes discover forgotten expenses or [correct earlier entries](ledger.md#edits) after settlement has begun.
>
> They typically record substantial late expenses as soon as they discover them, complete the original plan’s transfers and then settle any remaining balances.
> They may resolve minor expenses informally outside Tabacus.
>
> Members may [forgive small outstanding amounts](payments.md#debt-forgiveness) or simply let them carry forward.
> They may find repeated reminders about these amounts frustrating.

### Design priorities

Members should be able to settle independently, even if they follow an earlier plan.
Following different versions of a plan can lead to extra transfers.
A member may pay more than they owe or receive money they need to pass on to someone else.
These are acceptable tradeoffs for letting members settle at their own pace.

Tabacus accounts for every [recorded payment](payments.md#recording) and suggests how to settle any remaining balances.
Members should be able to [understand why](balances.md#breakdown) they still owe money or have money to collect after following a suggestion.

Tabacus aims to keep the number of payments low and distribute them evenly where possible.
We accept occasional extra payments and an uneven distribution to keep the rule simple, suggestions stable and settlement practical for large groups.

Forgotten expenses, [delays in recording transfers](payments.md) and corrections after settlement deserve particular attention.
All can occur even when members follow the plan exactly.
Complex interactions between simultaneous edits, deliberately partial payments and delayed external transfers carry less weight because we expect them to be rare.

## Small balances

Roommates might carry a few dollars forward indefinitely, while friends finishing a Trip might prefer to settle every cent.

Each group can set a *Reminder threshold*, which defaults to $0.50.
Setting it to $0 allows reminders for any outstanding balance.

Tabacus applies the threshold independently to each member’s [balance](balances.md).
When the amount a member owes or can collect is at or below the threshold, Tabacus skips settlement reminders, badges and prompts for that member.

**The threshold has no effect on balances or settlement plans.**
Members can still see their full balances and all suggested payments, including those below the threshold.
Small balances carry forward and may affect future settlement suggestions.

Members may [forgive a small outstanding amount](payments.md#debt-forgiveness) to settle it.
A group can still be [unsettled](balances.md#settlement-status) even when nobody receives a reminder.

> [!example]- Many small debts add up
> Fifty members each owe 50¢ and Ana has $25 to collect.
>
> With the default threshold, none of the fifty members receives a settlement reminder.
> Ana’s $25 balance remains above the threshold.
