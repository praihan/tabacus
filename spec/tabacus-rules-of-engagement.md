# Tabacus rules of engagement

Every expense and payment belongs to exactly one group. Each group settles separately, even when two groups have the same members. These rules use one currency throughout.

## Groups and members

| Group | Membership |
|---|---|
| **Circle** | An ongoing group that starts with its founding members and no ledger entries. Membership is fixed at creation. A couple can use a two-person Circle. |
| **Trip** | A temporary group that people can join as it unfolds. Someone without an account can take part as an **NPC**. |

Each person gets a stable **group-member ID** when they join a Circle or Trip. An NPC gets one when their spot is created and keeps it when they claim that spot through an invite. Their expenses, payments, and balance follow that same ID. Wherever a rule calls for **member order**, use ascending group-member ID.

In either group, any member can enter or edit an expense or payment. A saved edit takes effect immediately.

Any member can mark a Trip **ended**. It leaves the active Trips list. Members can still see what they owe, record payments, enter late bills, and make corrections. A member is **settled** whenever their balance in that group is zero.

> **Example · Separate groups.** You owe Maya $30 in *Camping*. Maya owes you $20 in *Household*. Paying her $30 in *Camping* settles you there. You can still collect $20 in *Household*.

## Group entries

The group ledger has three dated entry types — **expense**, **payment**, and **named split definition**. An edit or deletion is recorded in the history of the entry it affects.

### Expense

An expense records its bill date, the merchant charge, who paid it, and how to split the cost. Someone can pay the whole bill and have no share of it. If the merchant returns money, edit the expense to record each amount returned and the member who received it.

The **final cost** is the charge minus all refunds and must be zero or greater. Each member’s **net contribution** is what they paid the merchant minus what the merchant returned to them. A member can have a negative net contribution.

| Choice | What the expense keeps | When the amount changes |
|---|---|---|
| One payer | The member who paid the merchant | That member covers the full charge before refunds. |
| Multiple payers | The exact amount each member paid the merchant | If the charge is corrected, update the amounts paid to match the revised charge. |
| Equal, by shares, or by percentage | The participants and their proportions | Recalculate each person’s share of the final cost. |
| By exact amount | A one-off split with a specific amount per participant | Update the shares until they add up to the final cost. |

Save a correction once both the net contributions and the shares add up to the final cost. For proportional splits, round each share down to whole cents. Assign leftover cents one at a time, largest fractional remainder first. Break equal remainders by member order.

> **Example · Multiple payers.** An $80 parking bill is split equally between Maya and Leo. You pay $60 and Maya pays $20. From this bill, you’re owed $60, Maya owes $20, and Leo owes $40. If the bill becomes $90, their shares become $45 each. The person editing the bill still needs to assign the extra $10 on the payer side.

> **Example · Rounding.** Maya (ID 2), Leo (ID 5), and Jo (ID 8) split $10 equally. Each share rounds down to $3.33. Their remainders tie, so Maya gets the extra cent and her share is $3.34.

> **Example · Full refund to one member.** Maya and Leo each paid $10 for bowling. The alley returns $20 to Maya. Record the refund on the bowling expense. The final cost and both shares are $0. Maya’s net contribution is −$10 and Leo’s is +$10, so Maya owes Leo $10. When she sends him the money, record a payment.

### Payment

Record a payment once money changes hands. Enter the actual sender, recipient, and amount intended to apply to this group, even if they differ from a suggestion. A member can record a transfer between two other members or NPCs. The history identifies who entered it. An intentional overpayment leaves a credit in the same group.

> **Example · A credit.** You owe $18 in a two-person Circle and pay $20, intending the full amount to count. Recording $20 leaves you $2 to collect there. If the extra $2 was “keep the change,” record the $18 you intended to settle.

### Named split definition

A **one-off split** keeps the agreement on that expense. A **named split** is a reusable, dated rule in one group. It can cover any subset of that group’s members. Exact-amount splits are one-off only.

Choosing **Equal** gives one share to each selected member. Selecting everyone uses the group’s current members, including Trip NPCs. The split remembers those people. A later arrival joins that split when someone explicitly includes them.

A group’s **default** only preselects a named split at entry time. Members can choose another split before saving. If there’s no default, or the default had no definition on the bill date, the form starts on *One-off*. Other named splits valid on that date are still available.

> **Example · A new arrival.** You save *Meals* as equal shares for three campers. Jo joins. A new dinner using *Meals* still splits three ways. For a dinner with Jo, choose a one-off split for all four. To make four the usual lineup, add a dated change to *Meals*.

## Dates and corrections

- Bill dates, payment dates, and split effective dates identify a calendar day.
- A bill defaults to the date it is entered. Members can choose a different bill date. Entries on the same date follow entry order, with **named split definitions effective at the start of the day**.
- A bill using a named split uses the latest definition effective on or before its bill date. Each named split has at most one definition per date. To correct that day’s definition, edit the existing entry.
- Any group member can add, correct, or move a split definition to another date, including the initial definition.
- Any group member can use **Delete** on an expense, payment, or named split definition entered by mistake. Tabacus excludes the deleted entry from calculations and keeps it in the edit history with who deleted it.
- When a named split definition is added, edited, moved, or deleted, recalculate affected bills using the latest remaining definition of that split effective on or before each bill’s date.
- **Block the entire change if it would leave any undeleted bill without a valid definition of its chosen split.** Show which bills would lose their definition.
- The edit history records who made each change, what they changed, and the instant the group accepted it. Edits appear in acceptance order, including when two edits share a timestamp. A correction to an expense or split can reopen a settled balance. Payments already recorded still count at the amounts applied to the group.

> **Example · A backdated bill.** *Rent* is 60/40 from September 1 and 50/50 from October 1. A $1,000 bill entered in October but dated September 28 uses 60/40. Correcting the September definition to 70/30 changes that bill to $700 and $300. October bills still use 50/50. A September bill with its own one-off split keeps its own rule.

> **Example · Deleting a split definition.** *Rent* is 60/40 from September 1 and 50/50 from October 1. Deleting the October definition makes a $1,000 October bill fall back to September’s rule. Its shares become $600 and $400. Deleting the September definition **instead** would leave the September 15 rent bill without a rule. Tabacus blocks that deletion and identifies the September 15 bill.

> **Example · Refund after settlement.** Maya paid $100 for a cabin split equally with you. You paid her $50. The host refunds Maya $20. Recording that refund on the cabin bill brings its final cost to $80. Your share is now $40, your $50 payment still counts, and Maya owes you $10.

> **Example · Duplicate payment.** You send Maya $20 once, but both of you record it. Delete either copy. The group counts one $20 payment, and the history explains what happened to the other entry.

## Balances and settlement suggestions

For each member, start with their net contributions to group expenses, subtract their shares, add payments they sent, and subtract payments they received. A positive balance is money to collect. A negative balance is money to pay. Members can open the full breakdown to see how the expenses and payments add up.

1. Suggest payments directly from members with a net debt to members with a net credit. For each chosen pair, suggest the smaller of the sender’s remaining debt and the recipient’s remaining credit. Members can make these payments in any order.
2. Choose a plan that settles the group in the **fewest payments**.
3. If several plans tie, sort each plan’s transfers by sender ID, then recipient ID, then amount in cents, all ascending. Compare the sorted lists from the top. At the first difference, choose the plan with the lower value.

The same balances and member IDs always produce the same suggestions. Giving earlier suggestions priority in a tie would make the result depend on how the group reached those balances.

> **Note · A changed recipient.** Someone else’s partial payment can change whom you’re asked to pay even when the amount you owe stays the same.

> **Example · One payment settles a chain.** You owe Maya $30 for the cabin, and Leo owes you $30 for the rental car. Your Trip balance is zero. Tabacus suggests Leo pay Maya $30. If Leo actually pays you instead, record that payment. Leo is then settled, and you owe Maya $30.

> **Example · Equally short plans.** You (ID 1) and Jo (ID 8) each owe $20. Maya (ID 2) and Leo (ID 5) are each owed $20. Either pairing takes two transfers. Both sorted lists start with you as sender, and Maya has the lower recipient ID. Tabacus suggests you pay Maya and Jo pays Leo.
