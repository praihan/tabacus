# Tabacus research map

Updated 2026-12-13 in the working tree based on `3065365`. The accepted
Casebook contains 38 scenarios.
Four routine candidates are open. They cover [electricity](coverage/004-electricity/finding.md),
[receipt entry](coverage/005-receipt/finding.md), [full payments](coverage/007-full-payment/finding.md)
and [a dinner agreement](coverage/012-dinner-agreement/finding.md).
Ask `$tabacus-review` for the current inbox.

## Behavioral coverage

Counts describe accepted examples. The investigation column records where
we have deliberately looked for surprises beyond those examples. A gap is
a question worth asking, even when nearby rules already have tests.

| Area | Accepted | Investigation so far | Gap worth exploring |
| --- | ---: | --- | --- |
| [Groups and history](../scenarios/groups/) | 6 | [009](findings/009-net-between-circles/finding.md) shows why applying the agreed $20 net payment to Home leaves $50 owed each way across Home and Studio. Re-entering a wrong-Circle payment also leaves the first ledger outstanding. | Replay deletion and re-entry when supported. |
| [Expense totals](../scenarios/expenses/test_totals.py) and [contributions](../scenarios/expenses/test_contributions.py) | 3 | [006](findings/006-grocery-advance/finding.md) covers an advance, [010](findings/010-zero-contributor/finding.md) a $0 payer row, and [011](findings/011-stale-payer-edit/finding.md) a payer correction carrying an outdated total. | How does an entry screen handle a stale total? The rules runner cannot observe it. |
| [Charge corrections](../scenarios/expenses/test_charge_corrections.py) | 5 | [013](findings/013-unrelated-receipt/finding.md) reroutes a nonparticipant’s $100. [014](findings/014-swapped-payers/finding.md) shows $120 changing hands between offsetting corrections. [015](findings/015-return-routes/finding.md) covers zeroing a duplicate. | How do members recognize which original payment a return covers? |
| [Rounding](../scenarios/expenses/test_rounding.py) | 4 | [005](coverage/005-receipt/finding.md) covers repeated ties. For a 2:1 split, intermediate [receipt subtotals](experiments/receipt_subtotals.py) can change a share even when both extreme layouts agree. | Evidence that accumulated rounding has a larger practical cost in a household. |
| [Named splits](../scenarios/splits/) | 8 | [004](coverage/004-electricity/finding.md) tracks an earlier payment. [012](coverage/012-dinner-agreement/finding.md) isolates a new agreement between two same-day bills. | Can a set of corrections leave the group settled while individual receipt shares are wrong? |
| [Payments](../scenarios/payments/) | 7 | Returning a $10 advance in [006](findings/006-grocery-advance/finding.md) adds two weekend transfers. [008](findings/008-scheduled-payment/finding.md) covers a scheduled installment and [016](findings/016-future-payment/finding.md) a future-dated entry that settles immediately. | Can members distinguish a promised payment from a recorded one? The Casebook can only represent the latter. |
| [Settlement](../scenarios/settlement/) | 5 | [007](coverage/007-full-payment/finding.md) checks full payments. 008 and 013 mix payment lists. [017](findings/017-lunch-transfers/finding.md) compares who makes the transfers in equally short plans. | When does making fewer sends for one buyer mean more incoming payments for a shopper? |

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

## Open questions

**Breadth**

- If two people each enter the same shop receipt under different references,
  what clues survive settlement that would help the household spot it?

**Depth**

- With four or more shoppers, can lowering the busiest buyer’s transfer
  count force a shopper to reconcile more incoming payments in every
  equally short plan? Three buyers and three shoppers could attain both
  minima together in the [tested grid](experiments/README.md#counting-incoming-payments-too).

**Challenge**

- Can a settled group still have the wrong shares on individual receipts
  when two allocation errors cancel?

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
| 2026-12-13 | `3065365` | Breadth | [010, zero contributor](findings/010-zero-contributor/finding.md). Listing Jo at $0 blocks the $48 correction until payer contributions are supplied. Omitting the row succeeds. Four replays, one independent prediction, direct rules API check. Entry-form behavior was outside scope. |
| 2026-12-13 | `3065365` | Challenge | [011, stale payer edit](findings/011-stale-payer-edit/finding.md). A payer change carrying Friday’s $80 can overwrite a corrected $100 or $60. Following it settles the ledger with Cy $20 short or overpaid. Four replays and one independent prediction. Actual form behavior remains untested. |
| 2026-12-13 | `3065365` | Breadth | [012, dinner agreement](coverage/012-dinner-agreement/finding.md). Starting a two-person agreement today credits Leo $20 for breakfast. Tomorrow’s start alone charges him $26.66 for dinner. A one-off dinner or a new split keeps him settled. Four replays through Sunday and one independent prediction. |
| 2026-12-13 | `3065365` | Depth | [013, unrelated receipt](findings/013-unrelated-receipt/finding.md). A one-cent payer correction moves Ana’s entire $100 in all 24 ID orders. A five-person variation leaves an uninvolved creditor forwarding $20. Five replays and one isolated model prediction per story. [Grid](experiments/contribution_changes.py) tests balances and assumed mixed payment lists. |
| 2026-12-13 | `3065365` | Challenge | [014, swapped payers](findings/014-swapped-payers/finding.md). Correcting two $60 receipts costs no payments if members wait. Settling on each fresh suggestion moves $120. Four replays, one independent prediction and a bounded 2–6 member check. |
| 2026-12-13 | `3065365` | Breadth | [015, return routes](findings/015-return-routes/finding.md). Voiding a duplicate charge sends Dev’s return to Bo instead of Cy. Both complete routes cost four transfers. They differed for 60 of 720 ID orders. Four replays, one independent prediction, no merchant refund. [Grid](experiments/return_routes.py) compares return legs. |
| 2026-12-13 | `3065365` | Breadth | [016, future payment](findings/016-future-payment/finding.md). A December 19 entry settles Jo on December 12. A second entry on bank confirmation makes Maya appear to owe $80 back. Four replays and one independent prediction. Bank state and UI validation were outside Casebook. |
| 2026-12-13 | `3065365` | Breadth | Wrong-Circle recovery boundary. One actual $40 lamp payment entered first in empty Studio and again in Home with ID `bank-482` leaves Studio asking for $40 back. Home alone settles both. Two replays. An independent model expected a move or undo. Deletion is deferred, so no new candidate. [Scope examples](../scenarios/groups/test_scope.py) |
| 2026-12-13 | `3065365` | Challenge | [Subtotal experiment](experiments/receipt_subtotals.py). Jo owes $4.99 for a 2:1 receipt entered whole or by line, $5 if the two rice bags are grouped. One model expected $4.99 but allowed $5. Four layouts twice. Across all tested 12-line 2:1 and nine-line 3:2:1 residue lists with agreeing endpoints, the largest gap for the last member was 3¢. Linked to 005 without opening another rounding item. |
| 2026-12-13 | `3065365` | Breadth | [017, Friday lunches](findings/017-lunch-transfers/finding.md). Ana and Bo owe $30 each but make twelve and four payments. Two apiece each Friday is equally short. Recomputing a tie-break that favors two apiece can redirect Bo after Ana pays in full. Three replays, 120 ID orders, one independent model prediction and [bounded comparisons](experiments/README.md#sharing-the-work-of-paying). |

**Suggested next direction — challenge.** Check whether two mistakes about
who shared two bills can cancel on the balances screen after settlement.
Vary one bill’s amount by a cent to see which signs of the error survive.
[014](findings/014-swapped-payers/finding.md) covered who paid the shop.
