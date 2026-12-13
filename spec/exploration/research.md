# Tabacus research map

Updated 2026-12-13 in the working tree based on `588b7ce`. The accepted
Casebook contains 38 scenarios. Findings 001 and 002 contain eight cases.
Routine candidate 004 contains three electricity cases.
Ask `$tabacus-review` for the current inbox.

## Behavioral coverage

Counts describe accepted examples. The investigation column records where
we have deliberately looked for surprises beyond those examples. A gap is
a question worth asking, even when nearby rules already have tests.

| Area | Accepted | Investigation so far | Gap worth exploring |
| --- | ---: | --- | --- |
| [Groups and history](../scenarios/groups/) | 6 | Existing examples cover independent Circles, reused IDs and ordering. | Recovery after recording a real payment in the wrong Circle. |
| [Expense totals](../scenarios/expenses/test_totals.py) and [contributions](../scenarios/expenses/test_contributions.py) | 3 | Existing examples cover zero and negative charges and a payer covering their share. | What if several payers change their contributions after someone settles? |
| [Charge corrections](../scenarios/expenses/test_charge_corrections.py) | 5 | The cabin example tested an edit while people were paying. | Corrections after an intentional overpayment. |
| [Rounding](../scenarios/expenses/test_rounding.py) | 4 | Probed a one-cent increase and its effects on shares and suggestions. | Cumulative impact of repeated ties on everyday bills. |
| [Named splits](../scenarios/splits/) | 8 | Rent examples isolate dated edits. [004](coverage/004-electricity/finding.md) tracks a removed participant’s payment across two bills. | A correction affecting several bills under the same definition. |
| [Payments](../scenarios/payments/) | 7 | Compared partial and full payments in four-member groups. In 004, a September payment covers an October share and leaves a credit. | What happens to an intentional credit when several payers correct a bill? |
| [Settlement](../scenarios/settlement/) | 5 | Tested changes of recipient, outdated instructions and reverse order. | Does a full suggested payment ever redirect another sender in a larger group? |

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
gives no estimate of real-world frequency. The full-payment result leaves
larger groups and different member orderings open.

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

- Can an ordinary entry mistake leave a surprising balance after the
  member corrects everything the current simulator lets them change?
- What happens to an intentional credit if several payers correct a bill?

**Depth**

- Can a partial payment increase the minimum number of remaining transfers?
- Does a corrected bill redirect someone who had no share of it? Hold the
  history fixed and vary member order to isolate tie-breaking.

**Challenge**

- Can following one suggestion in full redirect another sender in a group
  of five or more? Compare the remaining plan with the original instructions.
- Can two ways of recording the same events produce materially different
  obligations? Check a combined receipt against separate line items.

**Deferred.** Revisit merchant refunds after settlement, deleting entries,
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
| 2026-12-08 | `0c74cae` | Depth | Settlement stability. Findings 001 and 002, coverage 003. All six candidates replayed. No independent member predictions were collected. |
| 2026-12-12 | `a5a4fb6` | Review | Compared entry order and refreshed suggestions in 001. Added two replays. Changed-recipient warnings remain open. |
| 2026-12-13 | `588b7ce` | Breadth | [004, electricity](coverage/004-electricity/finding.md). At $90 in October, Jo pays Leo $10. Routing it through Maya also settles in two transfers. At $120, Leo breaks even. Three replays, one Circle and one independent model prediction. |

**Suggested next direction — challenge.** Compare a shared shopping receipt
entered as one total with the same purchases entered item by item. This tests
whether rounding across repeated items changes what a housemate actually pays.
