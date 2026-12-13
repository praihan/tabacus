# Tabacus research map

Updated 2026-12-13 on `a111e5c` with 38 accepted Casebook scenarios.
Six routine findings are open. They cover [electricity](findings/004-electricity/finding.md),
[receipt entry](findings/005-receipt/finding.md), [full payments](findings/007-full-payment/finding.md),
[a dinner agreement](findings/012-dinner-agreement/finding.md), [two card slips](findings/020-card-slips/finding.md)
and [a lost museum discount](findings/029-museum-discount/finding.md).
Ask `$tabacus-review` for the current inbox.

## Behavioral coverage

Counts describe accepted examples. The investigation column records where
we have deliberately looked for surprises beyond those examples. A gap is
a question worth asking, even when nearby rules already have tests.

| Area | Accepted | Investigation so far | Gap worth exploring |
| --- | ---: | --- | --- |
| [Groups and history](../scenarios/groups/) | 6 | [009](findings/009-net-between-circles/finding.md) shows why applying the agreed $20 net payment to Home leaves $50 owed each way across Home and Studio. Re-entry leaves a wrong-Circle payment outstanding. [034](findings/034-two-accounts/finding.md) shows both Circles settled with $60 still missing. | Replay deletion and re-entry when supported. |
| [Expense totals](../scenarios/expenses/test_totals.py) and [contributions](../scenarios/expenses/test_contributions.py) | 3 | [006](findings/006-grocery-advance/finding.md) covers an advance, [010](findings/010-zero-contributor/finding.md) a $0 payer row, and [011](findings/011-stale-payer-edit/finding.md) a payer correction carrying an outdated total. [020](findings/020-card-slips/finding.md) keeps both actual card contributions. Two genuine equal-price orders and one entered twice can have identical saved histories. | How does an entry screen handle a stale total? The rules runner cannot observe it. |
| [Charge corrections](../scenarios/expenses/test_charge_corrections.py) | 5 | [013](findings/013-unrelated-receipt/finding.md) reroutes a nonparticipant’s $100. [014](findings/014-swapped-payers/finding.md) shows $120 changing hands between offsetting corrections. [015](findings/015-return-routes/finding.md) covers zeroing a duplicate. [032](findings/032-room-pledges/finding.md) changes who gets $20 back after a lower room charge. | How do members recognize which original payment a return covers? |
| [Rounding](../scenarios/expenses/test_rounding.py) | 4 | [005](findings/005-receipt/finding.md) covers repeated ties. For a 2:1 split, intermediate [receipt subtotals](findings/005-receipt/notes.md) can change a share even when both extreme layouts agree. | Evidence that accumulated rounding has a larger practical cost in a household. |
| [Named splits](../scenarios/splits/) | 8 | [004](findings/004-electricity/finding.md) tracks an earlier payment. [012](findings/012-dinner-agreement/finding.md) isolates a new agreement between two same-day bills. [033](findings/033-storage-gap/finding.md) shows a $120 debt that appears only when a late receipt falls between checked bills. [035](findings/035-electricity-days/finding.md) reverses a $10 payment when the household counts days of residence instead of dividing each day’s cost. | [018](findings/018-class-rosters/finding.md) traced a wrong roster through settlement. How much history does a member need to recognize the related receipts? |
| [Payments](../scenarios/payments/) | 7 | Returning a $10 advance in [006](findings/006-grocery-advance/finding.md) adds two weekend transfers. [008](findings/008-scheduled-payment/finding.md) covers a scheduled installment and [016](findings/016-future-payment/finding.md) a future-dated entry that settles immediately. A gift can require a change to the [ticket share](findings/021-birthday-ticket/finding.md). | Two amounts to the same recipient can work while the [amount between them costs a transfer](findings/031-amount-to-cy/finding.md). How should a member compare those choices? |
| [Settlement](../scenarios/settlement/) | 5 | [007](findings/007-full-payment/finding.md) checks full payments. 008 and 013 mix payment lists. [017](findings/017-lunch-transfers/finding.md) compares who makes the transfers in equally short plans. | [019](findings/019-market-receipts/finding.md) isolates a trade-off between sends and receipts. Which workload limits matter to a group with several options? |

From `spec/` run `python -m pytest --collect-only -q scenarios` and count each ID once by file.

## What we learned

### A correction can make two versions of a plan disagree

In [001, the cabin](findings/001-cabin/finding.md), Cy and Dev each covered
$200 of a $400 booking. Dev's one-cent correction swapped the recipients.
Following the original instructions left one cent outstanding. When Ana
followed the original plan and Bo followed the revision, Cy had to forward
$100 to Dev. Both transfers happened before either was recorded.

The [four cases](findings/001-cabin/cases.py) verify the ledger outcomes.
Reversing entry order alone still leaves Cy forwarding $100. If the second
sender follows the suggestion after the first entry, Cy owes nothing in
either order. [Who saw which screen](findings/001-cabin/notes.md) is an
assumption in the story. Keeping both original recipients after the edit
would require a third transfer to settle exactly.

### A tie alone can also switch recipients

In [002, the lunch payment](findings/002-partial/finding.md), Bo paid Cy
$10 of $20. Ana's $10 payment changed from Dev to Cy. Both pairings still
took two transfers. Member order broke the tie. The [cases](findings/002-partial/cases.py)
show that paying $9 kept both recipients and paying $20 left Ana paying Dev.
After the half payment, Ana can still pay Dev and Bo can finish paying Cy.
This distinguishes a tie-break from the minimum-transfer constraint in 001.

The [payment experiment](experiments/scheduled_grid.py) used two debtors
and two creditors with $10–$80 balances in $10 steps. The other sender's
recipients changed after 350 of 2,184 partial payments and none of 912
full payments. Another 70 partial payments kept those recipients but changed
amounts enough to [require forwarding](findings/008-scheduled-payment/notes.md)
when the two plans were mixed. These counts describe only the tested grid.

### What happens when someone pays a suggestion

In [007](findings/007-full-payment/finding.md), recording any suggested
payment in full leaves every unpaid sender, recipient and amount in place.
That held for all 24 payment orders in the ticket story and 584,736
individual full payments across the bounded five- to eight-member grids.
The [bounds and argument](findings/007-full-payment/notes.md)
assume the payment is the only change.

[008](findings/008-scheduled-payment/finding.md) supplies the consequence
identified in [D001](decisions/D001-partial-payment-ties.md). Bo finishes
paying his original recipient while Ana follows the refreshed suggestions.
Cy must forward $100. Both consistent plans settle directly in the same
number of transfers. When only the installment is recorded, seeing the
original sender and recipient still paired means everyone’s remaining
instructions hold. When the pair disappears, using both lists can leave
even two creditors forwarding money. [Installment grid and argument](findings/008-scheduled-payment/notes.md)

### Who does the work of settling

In [013](findings/013-unrelated-receipt/finding.md), changing who covered
one cent of a separate receipt redirects Ana’s entire $100. An uninvolved
creditor can be left forwarding $20. In [015](findings/015-return-routes/finding.md),
zeroing a duplicate after reimbursement can send the return to someone who
never paid that member. Reversing the original payments also settles the group.

In [017](findings/017-lunch-transfers/finding.md), equally priced lunches
give Ana three payments and Bo one, four weeks running. Two apiece is
equally short. Preferring that route whenever balances change can redirect
Bo after Ana follows a suggestion in full. [Workload comparisons](findings/017-lunch-transfers/notes.md)

### Order, rounding and historical edits

- [003, reverse order](findings/003-reverse/notes.md) is covered by
  [settlement.second_recipient_first](../scenarios/settlement/test_payment_order.py).
  Jo pays Leo $20 first. Maya's $30 stays due, then everyone settles.
  This example covers one sender with two recipients.
- In an early simulator probe, increasing a 5:3:1 bill from $9.04 to
  $9.05 reduced the smallest share from $1.01 to $1.00. The reviewer
  considered the isolated cent low priority. No candidate was filed.
- In the [accepted rent cases](../scenarios/splits/test_corrections.py),
  a September correction reopens a settled balance, preserves Jo's
  payment and leaves October's separately dated agreement in effect.
  In the [three-person electricity case](findings/004-electricity/finding.md),
  removing Leo from September leaves his $40 payment on record. His $30
  October share leaves him $10 to collect from Jo. At $40 each in October,
  Leo is settled. Both bills were in the same Circle.

In [018](findings/018-class-rosters/finding.md), equal-price classes hid two
pupils’ exchanged shares until a price correction. [021](findings/021-birthday-ticket/finding.md)
traces a gift to the ticket share, and [022](findings/022-one-off-dinner/finding.md)
records the cost of replacing a saved one-off roster. A dated exception
in [023](findings/023-temporary-meals/finding.md) can make $150 change hands
for a $30 correction. In [026](findings/026-rehearsal-payments/finding.md),
correcting the later receipt first makes Jo pay twice. Waiting or entering
Saturday first lets Jo pay $60 once. In the [two-date grid](experiments/save_sequences.py),
earlier-first saved transfers at equal cash in 252 of 6,156 three-member
roster changes with weights through two and $60 bookings. For three $60
bookings, 9,768 of 41,160 four-person histories let one member handle
fewer transfers by paying between saves. In [028](findings/028-shuttle-shares/finding.md),
the same two shuttle edits leave Leo collecting $12 for five seats or
settled under two $60 pledges. With [three classes](findings/021-birthday-ticket/notes.md#what-leo-needs-to-check),
Leo needs the gift used before his class to tell whether he pays or collects.

[019](findings/019-market-receipts/finding.md) compares a two-transfer
limit for diners and shoppers. The [search results](findings/019-market-receipts/notes.md)
give the tested bounds. Even when only diners care, one extra payment
can cut the busiest diner from three sends to two. The [three $30 boxes](findings/019-market-receipts/notes.md#when-only-the-diners-care)
also explain why one more shopper deposit is necessary. [Nine members](findings/019-market-receipts/notes.md#why-nine-members)
is the minimum for extra transfers to attain both sides’ separate optima.
[024](findings/024-pending-excess/finding.md)
and [025](findings/025-two-bank-installments/finding.md) distinguish money
that moved from possible bank outcomes. One early payment can cost up
to [two extra transfers](findings/025-two-bank-installments/notes.md). In the team order,
Ana’s early $20 to Fay turns one $50 reimbursement into three even though
that same $20 appears before any bank clears and after all three do.
[Bank comparisons](findings/024-pending-excess/notes.md). In [027](findings/027-pastry-payments/finding.md),
separately usable $10 instructions compete for the same place in a shortest plan.
Even when [any pair works](findings/027-pastry-payments/notes.md), all three
can cost an extra transfer. [Joint checks](experiments/joint_bank_choice.py)
[030](findings/030-cardholder-order/finding.md) compares ordinary group settlement
with paying each cardholder out of the money available that day.

## Open questions

**Breadth**

- Jo sends $20 for an $18 share and says “keep the change.” When the
  receipt is corrected, what happens to the $2 she meant as a thank-you?

**Depth**

- If a housemate asks to keep a [credit](findings/006-grocery-advance/finding.md)
  for groceries, can she pay for dinner without using it?

**Challenge**

- Can a housemate’s share of the bill they are correcting stay unchanged
  while their share of an earlier bill on the same terms changes materially?

**Deferred.** Wrong-Circle recovery needs the written delete-and-re-enter
path. The [rules vocabulary](../tabacus_rules/groups.py) and
[Casebook](../casebook/declaration/vocabulary.py) can record payments but
offer no payment move or deletion. Revisit merchant refunds, deleting entries,
and Trip membership changes including NPCs when both the simulator and
Casebook support each action.

## Human feedback

The reviewer treated a cent of rounding as ordinary and a change in who
receives $100 as worth investigating. Favor plausible household stories.
Look for practical consequences before proposing changes to simple rules.
A UI explanation may suffice. Do not infer social ties from accounting data.

[002's review](findings/002-partial/notes.md) settled the partial-payment tie.
The owner chose the existing rule because keeping Ana's recipient steady
would make the suggestion depend on the group's earlier plan.
[Decision D001](decisions/D001-partial-payment-ties.md)

## Recent work

| Date | Revision | Strategy | Scope and result |
| --- | --- | --- | --- |
| 2026-12-13 | `800c619` | Breadth | [029, museum discount](findings/029-museum-discount/finding.md). Two $50 tickets cost more than the $90 three-person quote. With free cancellation Nia gets $30 back. If she covers the other two fare increases, she owes $10 more despite receiving no ticket. Five replays and two fresh predictions. Only the final $100 was paid to the merchant. |
| 2026-12-13 | `800c619` | Challenge | [030, outing receipts](findings/030-cardholder-order/finding.md). Ana’s $20 to Bo belongs to the group plan and pays her bus receipt. Doing it first leaves only $10 available for three other receipts, so matching every card takes eight transfers instead of four. Netting takes two. Four replays, a fresh prediction, 600 transfer-count checks and [73,152 reachable cash states](findings/030-cardholder-order/notes.md). Cash budgets and matching individual receipts are assumptions. |
| 2026-12-13 | `800c619` | Breadth | [021, one gift across two classes](findings/021-birthday-ticket/notes.md). Both receipt orders spend Maya’s $60 but can charge opposite pupils $40. Raising Saturday’s fee by $10 leaves everyone shown settled until the gift is reapplied, when Leo owes the whole $10 for the change to Jo’s class. At $20 extra, Jo owes $5 and Leo $15. Five new replays and two separate independent predictions. Priority is the family’s explicit agreement. |
| 2026-12-13 | `800c619` | Challenge | [031, amount to Cy](findings/031-amount-to-cy/finding.md). After Bo’s $20 installment, Ana can keep her $30 payment to Cy or use the new $10. Sending $20 instead costs the group a transfer. Three replays, one fresh prediction and [every cent through $30](experiments/recipient_amounts.py). In the four-person grid through $80, 1,680 of 8,256 payer-recipient pairs had a gap even at $10 increments. |
| 2026-12-13 | `800c619` | Depth | Eight-hour audit, 10:11–18:11 UTC. The [market grid](findings/019-market-receipts/notes.md) completed 13,630,352 distinct allocations across eight group sizes. Both individual limits conflicted on a shortest plan in 36,648 cases. Extra transfers met both in 353. The [one- and two-commitment grids](findings/024-pending-excess/notes.md) checked when a member has to forward money. The [three-bank comparison](findings/025-two-bank-installments/notes.md#intermediate-outcomes) checked every intermediate outcome. [025](findings/025-two-bank-installments/finding.md) shows the two-extra upper bound is attainable. |
| 2026-12-13 | `d6616ed` | Breadth | [032, room pledges](findings/032-room-pledges/finding.md). An $80 room and $40 pizza use both $60 advances. Keeping equal room shares can send $20 to Maya and back. With $20 pizza, only the room split has to change to redirect the whole $20 return from Maya to Jo. [Four replays](findings/032-room-pledges/cases.py), one fresh prediction for the $40 order. The family supplies the spending limits. |
| 2026-12-13 | `a111e5c` | Challenge | [033, storage gap](findings/033-storage-gap/finding.md). Backdating solo terms from November 30 to the agreed 15th by adding a definition changed neither checked bill. A late $240 bill dated the 15th otherwise makes Maya pay $120 and collect it back. On the 14th she really owes $120. [Three replays](findings/033-storage-gap/cases.py) and one fresh prediction. The dates come from the household. |
| 2026-12-13 | `a111e5c` | Breadth | [034, two accounts](findings/034-two-accounts/finding.md). Counting Friday’s $60 in both Circles makes Studio ask Maya to return Saturday’s genuine $60. Sending it back leaves both settled and Maya short $60. [Three replays](findings/034-two-accounts/cases.py) and one fresh prediction. Bank counts come from the story. Deletion remains unavailable. |
| 2026-12-13 | `a111e5c` | Breadth | [035, electricity days](findings/035-electricity-days/finding.md). With a $70 advance, a $240 month and a move halfway through, the dated split returns all $70. Counting days in residence asks Jo for $10. Dividing each day equally among its residents returns $10 as agreed. [Three replays](findings/035-electricity-days/cases.py) and a fresh prediction. The household specifies equal daily cost. |
| 2026-12-13 | `a111e5c` | Depth | [021, three classes](findings/021-birthday-ticket/notes.md#what-leo-needs-to-check). Each pupil has $60 in fees and paid $30. Jo’s $50 Friday class makes Leo pay her $20. At $10 for Friday he collects $20 from her. The $60 gift is applied in class order. Three [new replays](findings/021-birthday-ticket/cases.py) and a fresh prediction for $50 Friday. |

**Suggested next direction — breadth.** Revisit “keep the change” after
a receipt correction. A payment that seemed to settle the first bill can
leave the household disagreeing about how much of the transfer still counts.
