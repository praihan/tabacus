+++
status = "open"
areas = ["payments", "settlement"]
+++

# Bo’s scheduled payment can leave Cy forwarding $100

Dev bought Ana a $100 ticket. Cy bought Bo two tickets for $200. On Friday
Bo sends Cy $100 and records it. His bank is set to send Cy the other $100
on Saturday. Ana checks the app before that second payment is recorded.

**Member expectation.** A fresh model predicted Ana would pay Dev and Bo
would let the scheduled payment go to Cy and record it once. It allowed that
the transfer might have arrived before anyone entered it. It expected the
ticket agreements and Friday’s payment to stand.

**Design.** After Friday’s payment, both senders owe $100 and both recipients
can collect $100. Both pairings settle in two payments. The member-ID
tie-break now pairs Ana with Cy. The bank instruction exists outside the
ledger. [Decision D001](../../decisions/D001-partial-payment-ties.md)

| What happens on Saturday | Result after Ana and Bo each send $100 |
| --- | --- |
| Ana follows the refreshed plan and Bo’s bank pays Cy | Cy must forward $100 to Dev |
| Both keep their original recipients | Everyone is settled |
| Both use the refreshed recipients | Everyone is settled |
| Bo’s bank transfer is recorded before Ana checks | Ana is directed to Dev and everyone settles |

Swapping Cy’s and Dev’s IDs keeps the original recipients after the half
payment. The five cases check entries and suggestions. The bank schedule
and who saw which plan are facts supplied by the story. [Replays](cases.py)

**Review question.** D001 named an avoidable transfer as a reason to look
again. This example produces one even though the bill never changed and
both plans were equally short. Showing Bo that his remaining $100 changed
recipient could help while he can still change the bank instruction. Keeping
the earlier pairing would also work here, at the history-dependence cost the
owner recorded. [Bounded comparison](../../experiments/scheduled_grid.py)
