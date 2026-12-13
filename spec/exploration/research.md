# Tabacus research map

Updated 2026-12-13 in the working tree based on `800c619`. The accepted
Casebook contains 38 scenarios.
Six routine candidates are open. They cover [electricity](coverage/004-electricity/finding.md),
[receipt entry](coverage/005-receipt/finding.md), [full payments](coverage/007-full-payment/finding.md),
[a dinner agreement](coverage/012-dinner-agreement/finding.md), [two card slips](coverage/020-card-slips/finding.md)
and [a lost museum discount](coverage/029-museum-discount/finding.md).
Ask `$tabacus-review` for the current inbox.

## Behavioral coverage

Counts describe accepted examples. The investigation column records where
we have deliberately looked for surprises beyond those examples. A gap is
a question worth asking, even when nearby rules already have tests.

| Area | Accepted | Investigation so far | Gap worth exploring |
| --- | ---: | --- | --- |
| [Groups and history](../scenarios/groups/) | 6 | [009](findings/009-net-between-circles/finding.md) shows why applying the agreed $20 net payment to Home leaves $50 owed each way across Home and Studio. Re-entering a wrong-Circle payment also leaves the first ledger outstanding. | Replay deletion and re-entry when supported. |
| [Expense totals](../scenarios/expenses/test_totals.py) and [contributions](../scenarios/expenses/test_contributions.py) | 3 | [006](findings/006-grocery-advance/finding.md) covers an advance, [010](findings/010-zero-contributor/finding.md) a $0 payer row, and [011](findings/011-stale-payer-edit/finding.md) a payer correction carrying an outdated total. [020](coverage/020-card-slips/finding.md) keeps both actual card contributions. Two genuine equal-price orders and one entered twice can have identical saved histories. | How does an entry screen handle a stale total? The rules runner cannot observe it. |
| [Charge corrections](../scenarios/expenses/test_charge_corrections.py) | 5 | [013](findings/013-unrelated-receipt/finding.md) reroutes a nonparticipant’s $100. [014](findings/014-swapped-payers/finding.md) shows $120 changing hands between offsetting corrections. [015](findings/015-return-routes/finding.md) covers zeroing a duplicate. | How do members recognize which original payment a return covers? |
| [Rounding](../scenarios/expenses/test_rounding.py) | 4 | [005](coverage/005-receipt/finding.md) covers repeated ties. For a 2:1 split, intermediate [receipt subtotals](experiments/receipt_subtotals.py) can change a share even when both extreme layouts agree. | Evidence that accumulated rounding has a larger practical cost in a household. |
| [Named splits](../scenarios/splits/) | 8 | [004](coverage/004-electricity/finding.md) tracks an earlier payment. [012](coverage/012-dinner-agreement/finding.md) isolates a new agreement between two same-day bills. | [018](findings/018-class-rosters/finding.md) traced a wrong roster through settlement. How much history does a member need to recognize the related receipts? |
| [Payments](../scenarios/payments/) | 7 | Returning a $10 advance in [006](findings/006-grocery-advance/finding.md) adds two weekend transfers. [008](findings/008-scheduled-payment/finding.md) covers a scheduled installment and [016](findings/016-future-payment/finding.md) a future-dated entry that settles immediately. A gift can require a change to the [ticket share](findings/021-birthday-ticket/finding.md). | Two amounts to the same recipient can work while the [amount between them costs a transfer](findings/031-amount-to-cy/finding.md). How should a member compare those choices? |
| [Settlement](../scenarios/settlement/) | 5 | [007](coverage/007-full-payment/finding.md) checks full payments. 008 and 013 mix payment lists. [017](findings/017-lunch-transfers/finding.md) compares who makes the transfers in equally short plans. | [019](findings/019-market-receipts/finding.md) isolates a trade-off between sends and receipts. Which workload limits matter to a group with several options? |

To refresh counts, run `python -m pytest --collect-only -q scenarios` from
`spec/` in the spec environment. Count each collected ID once by file.
Keep inbox candidates separate.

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

The [payment experiment](experiments/part_payments.py) varied two debtors'
and two creditors' balances from $10 to $80 in $10 steps. Each trial applied
one payment to the starting plan and compared the other sender's recipients.

| Payment toward a suggestion | Trials | Other sender's set of recipients changed |
| --- | ---: | ---: |
| Partial | 2,184 | 350 |
| Full | 912 | 0 |

Run `python -m exploration.experiments.part_payments` from `spec/`. The grid
gives no estimate of real-world frequency.

### What happens when someone pays a suggestion

In [007](coverage/007-full-payment/finding.md), recording any suggested
payment in full leaves every unpaid sender, recipient and amount in place.
That held for all 24 payment orders in the ticket story and 584,736
individual full payments across the bounded five- to eight-member grids.
The [bounds and argument](experiments/README.md#paying-a-suggestion-in-full)
assume the payment is the only change.

[008](findings/008-scheduled-payment/finding.md) supplies the consequence
identified in [D001](decisions/D001-partial-payment-ties.md). Bo finishes
paying his original recipient while Ana follows the refreshed suggestions.
Cy must forward $100. Both consistent plans settle directly in the same
number of transfers. When only the installment is recorded, seeing the
original sender and recipient still paired means everyone’s remaining
instructions hold. When the pair disappears, using both lists can leave
even two creditors forwarding money. [Installment grid and argument](experiments/README.md#finishing-an-installment-on-the-original-schedule)

### Who does the work of settling

In [013](findings/013-unrelated-receipt/finding.md), changing who covered
one cent of a separate receipt redirects Ana’s entire $100. An uninvolved
creditor can be left forwarding $20. In [015](findings/015-return-routes/finding.md),
zeroing a duplicate after reimbursement can send the return to someone who
never paid that member. Reversing the original payments also settles the group.

In [017](findings/017-lunch-transfers/finding.md), equally priced lunches
give Ana three payments and Bo one, four weeks running. Two apiece is
equally short. Preferring that route whenever balances change can redirect
Bo after Ana follows a suggestion in full. [Workload comparisons](experiments/README.md#sharing-the-work-of-paying)

### Order, rounding and historical edits

- [003, reverse order](coverage/003-reverse/notes.md) is covered by
  [settlement.second_recipient_first](../scenarios/settlement/test_payment_order.py).
  Jo pays Leo $20 first. Maya's $30 stays due, then everyone settles.
  This example covers one sender with two recipients.
- In an early simulator probe, increasing a 5:3:1 bill from $9.04 to
  $9.05 reduced the smallest share from $1.01 to $1.00. The reviewer
  considered the isolated cent low priority. No candidate was filed.
- In the [accepted rent cases](../scenarios/splits/test_corrections.py),
  a September correction reopens a settled balance, preserves Jo's
  payment and leaves October's separately dated agreement in effect.
  In the [three-person electricity case](coverage/004-electricity/finding.md),
  removing Leo from September leaves his $40 payment on record. His $30
  October share leaves him $10 to collect from Jo. At $40 each in October,
  Leo is settled. Both bills were in the same Circle.

In [018](findings/018-class-rosters/finding.md), equal-price classes hid two
pupils’ exchanged shares until a price correction. [021](findings/021-birthday-ticket/finding.md)
traces a gift to the ticket share, and [022](findings/022-one-off-dinner/finding.md)
records the cost of replacing a saved one-off roster. A dated exception
in [023](findings/023-temporary-meals/finding.md) can make $150 change hands
for a $30 correction. In [026](findings/026-rehearsal-payments/finding.md),
correcting the later receipt first makes Jo pay twice. In [028](findings/028-shuttle-shares/finding.md),
two saved shuttle rosters fit different agreements about Maya’s $24 share.

[019](findings/019-market-receipts/finding.md) compares a two-transfer
limit for diners and shoppers. The [search results](experiments/market-workload-results.md)
give the tested bounds. Even when only diners care, one extra payment
can cut the busiest diner from three sends to two. The [three $30 boxes](experiments/picnic-scaling.md#when-only-the-diners-care)
also explain why one more shopper deposit is necessary. [Nine members](experiments/smallest-market.md)
is the minimum for extra transfers to attain both sides’ separate optima.
[024](findings/024-pending-excess/finding.md)
and [025](findings/025-two-bank-installments/finding.md) distinguish money
that moved from possible bank outcomes. One early payment can cost up
to [two extra transfers](experiments/bank-payment-bound.md).
[Bank comparisons](experiments/bank-timing-results.md). In [027](findings/027-pastry-payments/finding.md),
separately usable $10 instructions compete for the same place in a shortest plan.
[030](findings/030-cardholder-order/finding.md) compares ordinary group settlement
with paying each cardholder out of the money available that day.

## Open questions

**Breadth**

- When two sponsors cover the same event, which unused amount can each
  carry over after a price correction?

**Depth**

- Which parts of a sponsor’s priority agreement would a member need
  to check why [someone else’s class fee](experiments/weekend-gift.md) changed what they owe?

**Challenge**

- How much can a correction to one dated household agreement change earlier
  receipts that the household already checked?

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
| 2026-12-13 | `800c619` | Depth | [026, rehearsals](findings/026-rehearsal-payments/finding.md). Saving Sunday first makes Jo pay Maya twice. Saturday first or waiting lets Jo make one $60 payment. All routes move $90. Three Casebook replays, a fresh member prediction and a [two-date grid](experiments/dated_order.py). With three members, weights through two and $60 bookings, earlier-first used fewer transfers at equal cash in 252 of 6,156 roster changes. |
| 2026-12-13 | `800c619` | Challenge | [026, two solo sessions](findings/026-rehearsal-payments/finding.md). Waiting minimizes total transfers and money moved, but Maya collects two $60 payments. Paying after each edit gives her one $120 transfer and leaves Jo collecting $60 from Leo. Two new replays and a fresh prediction. Among 41,160 four-person histories with three $60 bookings, 9,768 had a member who could handle fewer transfers by paying between saves. [Save-order comparison](experiments/save_sequences.py) |
| 2026-12-13 | `800c619` | Depth | [025, team clothing order](findings/025-two-bank-installments/finding.md). Ana’s early $20 to Fay can turn her one $50 reimbursement into three. The same instruction appears if no bank clears or all three do. Two extra transfers is the maximum for one payment that still fits both balances. Three new replays, a fresh prediction, [argument](experiments/bank-payment-bound.md) and [three-bank grids](experiments/three-bank-results.md). |
| 2026-12-13 | `800c619` | Challenge | [027, bakery order](findings/027-pastry-payments/finding.md). Either pastry buyer can use the original $10 instruction without lengthening settlement. If both do, Ana pays twice. In the three-box order every pair works but all three together cost an extra transfer. Six replays, two fresh predictions, [25,420 pairs](experiments/joint_bank_choice.py) in the five-member grid and [508 subset checks](experiments/bakery-orders.md). |
| 2026-12-13 | `800c619` | Breadth | [028, family shuttle](findings/028-shuttle-shares/finding.md). Identical $60 share edits, bank transfers and a settled screen fit five passengers sharing by seat or two $60 sponsorships. Confirming both guests makes Jo reimburse Leo $12. Confirming both pledges leaves Leo settled. Four replays and two separate independent predictions. The fare stays $120 and the submitted rosters are explicit. |
| 2026-12-13 | `800c619` | Breadth | [029, museum discount](coverage/029-museum-discount/finding.md). Two $50 tickets cost more than the $90 three-person quote. With free cancellation Nia gets $30 back. If she covers the other two fare increases, she owes $10 more despite receiving no ticket. Five replays and two fresh predictions. Only the final $100 was paid to the merchant. |
| 2026-12-13 | `800c619` | Challenge | [030, outing receipts](findings/030-cardholder-order/finding.md). Ana’s $20 to Bo belongs to the group plan and pays her bus receipt. Doing it first leaves only $10 available for three other receipts, so matching every card takes eight transfers instead of four. Netting takes two. Four replays, a fresh prediction, 600 transfer-count checks and [73,152 reachable cash states](experiments/receipt-cash.md). Cash budgets and matching individual receipts are assumptions. |
| 2026-12-13 | `800c619` | Breadth | [021, one gift across two classes](experiments/weekend-gift.md). Both receipt orders spend Maya’s $60 but can charge opposite pupils $40. Raising Saturday’s fee by $10 leaves everyone shown settled until the gift is reapplied, when Leo owes the whole $10 for the change to Jo’s class. At $20 extra, Jo owes $5 and Leo $15. Five new replays and two separate independent predictions. Priority is the family’s explicit agreement. |
| 2026-12-13 | `800c619` | Challenge | [031, amount to Cy](findings/031-amount-to-cy/finding.md). After Bo’s $20 installment, Ana can keep her $30 payment to Cy or use the new $10. Sending $20 instead costs the group a transfer. Three replays, one fresh prediction and [every cent through $30](experiments/recipient_amounts.py). In the four-person grid through $80, 1,680 of 8,256 payer-recipient pairs had a gap even at $10 increments. |
| 2026-12-13 | `800c619` | Depth | Eight-hour audit, 10:11–18:11 UTC. The [market grid](experiments/market-workload-results.md) completed 13,630,352 distinct allocations across eight group sizes. Both individual limits conflicted on a shortest plan in 36,648 cases. Extra transfers met both in 353. The [one- and two-commitment grids](experiments/bank-timing-results.md) completed 9 rows and the [three-bank comparison](experiments/three-bank-results.md) completed 12. Only complete bounds are reported. [025](findings/025-two-bank-installments/finding.md) shows the two-extra upper bound is attainable. |

**Suggested next direction — breadth.** When two people offer capped
contributions to the same event, can receipt edits preserve which
person’s unused contribution is still available for the next expense?
