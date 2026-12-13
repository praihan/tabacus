+++
status = "open"
areas = ["splits", "expenses", "payments"]
+++

# Leo can pay Jo’s $20 pottery surcharge while both see a settled balance

Maya books pottery for Jo and printmaking for Leo. Each covers their own
class. Both bookings say $60, and both pupils send Maya $60. The two saved
class rosters are reversed. On Monday Maya finds that pottery cost $80
and corrects its price.

**Member expectation.** A fresh model given the agreements, initial payments
and corrected receipt expected Jo to send Maya $20, Leo to be settled and
both $60 payments to stand. The model did not see the saved rosters.

**Design.** Each bill takes its shares from its own dated agreement. The
balance combines those shares across both bills. With equal prices, giving
each person the other class still charges each $60. The design lets a
member inspect each bill’s breakdown. [Group balances](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

| When Maya checks who attended | What the replay shows |
| --- | --- |
| Correct rosters from the start | Jo owes Maya the additional $20. |
| Swapped rosters, pottery price corrected | Leo alone owes Maya $20. A one-cent price change charges him the penny, too. |
| Fix both rosters before anyone pays again | Jo owes Maya $20. Leo stays settled. |
| Leo follows the $20 suggestion first | Everyone appears settled. Fixing the rosters then leaves Jo owing **Leo** $20. |

The payments tabulated here are recorded transfers. Attendance comes from
the story. The cases check both receipt allocations, the preserved payments
and the next suggested transfer. [Four Casebook replays](cases.py)

With shared classes, a cent can also leave the same pupils paying the
same additional amounts under both rosters. For three pupils with weights
up to four, that happened in 38,909 of 119,259 roster and starting-price
combinations. A $20 increase separated every pair of rosters in that grid.
[Experiment and bounds](../../experiments/class_rosters.py)

**Review question.** When a fee correction asks a settled member for more
money, would showing the class and the members assigned to it help them
check before paying? Checking both receipts in this example avoids a
second transfer from Jo to Leo.
