+++
status = "open"
priority = "routine"
areas = ["payments", "settlement"]
+++

# Ana pays one suggestion in full while both she and Cy still have a balance

Ana and Bo owe $60 and $40 for tickets. Cy paid the box office $20, Dev $50
and Eli $30. Ana is asked to pay Cy $10 and Dev $50. Bo is asked to pay Cy
$10 and Eli $30. Ana sends Cy the first $10.

**Member expectation.** A fresh model, given the purchase and Ana’s payment
before replay, expected Ana to pay Dev $50 and Bo to pay Cy $10 and Eli $30.
It allowed other routes since nobody had promised a particular recipient.

**Design.** The rules let members act in any order. The planner minimizes
payment count and compares equally short plans by sender, recipient and
amount. A full suggested payment can leave both parties with a balance.
[Settlement rules](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

**Observed behavior.** After Ana pays Cy $10, Ana still owes $50 and Cy can
collect $10. Every unpaid instruction stays identical. Paying Dev the full
$50 first also preserves the others. Paying Dev only $25 changes Bo’s
instructions to $15 for Cy and $25 for Dev. [Three replay cases](cases.py)

All 24 ways of recording the four original payments preserved the exact
unpaid list at each step and settled the group. The wider experiment also
checks amounts and recipients, including transfers that leave both members
with outstanding balances.

**Recommendation.** Keep the first case as a regression candidate for
refreshing a plan after someone pays. It catches treating a full suggested
payment as if it necessarily settled the sender or recipient. Each case
checks the observed plan. The comparison assumes no intervening entries.
[Why the unpaid list holds](notes.md) · [Larger-group experiment](../../experiments/full_payment_grid.py)
