+++
status = "open"
areas = ["expenses", "settlement"]
+++

# One cent on someone else’s receipt can redirect a whole payment

Cy bought Ana a $100 lift pass. Bo and Cy split a $199.98 rental equally.
They recorded that Cy and Dev paid the rental desk $99.99 each. The slips
show Cy paid $99.98 and Dev $100. Ana had no part in the rental.

| Ana still owes $100 | Ana’s instruction | Bo’s instruction |
| --- | --- | --- |
| Before the payer correction | Pay Cy $100 | Pay Dev $99.99 |
| After it | Pay Dev $100 | Pay Cy $99.99 |

**Member expectation.** A fresh model kept Ana paying Cy and Bo paying Dev,
with Cy sending Dev a penny. It also accepted pooled suggestions giving the
same net amounts. That extra penny transfer settled in replay.

**Design and result.** No expense share changed. Before and after the edit,
each debt exactly matched a different credit. Those are the only pairings
that settle in two transfers. All 24 member-ID orders gave the same switch.
With a $99.98 lift pass, only one cent of Ana’s payment changed recipient
in the tested order. [Settlement rules](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

**An uninvolved recipient can also have to send money.** In a five-friend
variation, Dev had $20 to collect both before and after a penny correction
to Cy and Eli’s private meal. Ana’s bank sent Dev the original $20. Bo’s
refreshed plan also sent Dev $20, leaving Dev to forward $20 to Eli.
Recording Ana’s two transfers before Bo checked let Bo settle with $29.99
to Eli and one cent to Cy. A second fresh model independently proposed
that route or Bo paying Eli $30 and Eli sending Cy a penny. The bank timing
is assumed. [Five replays](cases.py)

**Review question.** If a recipient-change notice is considered for
[001](../001-cabin/finding.md), who needs to see it? Restricting it to the
edited expense’s participants and payers would miss Ana, and in the second
story it would miss Dev. [Bystander experiment](../../experiments/contribution_changes.py)
