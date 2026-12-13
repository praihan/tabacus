+++
status = "open"
areas = ["settlement", "payments"]
+++

# Ana makes twelve bank transfers while Bo makes four for the same lunches

Ana and Bo each order $30 of food on Friday. Cy pays $10 at the bakery,
Dev $10 at the deli and Eli $40 for the rest. They repeat the pickup for
four weeks and settle each week before entering the next order.

| One Friday | Ana sends | Bo sends | Total transfers |
| --- | --- | --- | ---: |
| Current suggestions | $10 each to Cy, Dev and Eli | $30 to Eli | 4 |
| Equally short alternative | $10 to Cy and $20 to Eli | $10 to Dev and $20 to Eli | 4 |

**Member expectation.** A fresh model wanted both diners to cover $30 and
each shopper to be reimbursed. It proposed Ana making one payment and Bo
three, and explicitly allowed swapping those roles. It expressed no preference
for the more even workload.

**Design.** Eli must receive at least two transfers to collect $40 from
two $30 debtors. Cy and Dev need one each. Four is therefore the minimum.
The tie-break compares transfers by member IDs and amounts. Both plans use
only current balances. [Settlement rules](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

**Observed behavior.** Checking the current suggestion before every payment
gave Ana twelve and Bo four over four Fridays. Across all 120 ID orders, the
lower-ID buyer always made three per week. If either buyer sends Eli $20
first, both finish in two payments in every ID order. At $10, $20 and $30
advanced by the shoppers, only three transfers are needed and an uneven
count is unavoidable. [Three replays](cases.py)

**Alternative tested.** A tie-break that minimizes the largest number of
sends would initially suggest two apiece. But if Ana pays Cy the suggested
$10 first, that rule recomputes. It would then ask Ana to pay Dev and Eli
$10 each and Bo to pay Eli $30. Ana still makes three, and Bo’s unpaid
instruction changes after a full payment. This is a hypothetical planner
comparison. [Workload grid](../../experiments/lunch_effort.py) · [Refresh experiment](../../experiments/workload_refresh.py)

**Review question.** Would showing a second equally short route be worth
the extra choice? Simply preferring a more even workload at each refresh
gives up the full-payment stability measured in [007](../../coverage/007-full-payment/finding.md).
