+++
kind = "coverage"
example = "courts.agreement_last"
control = "courts.bill_last"
+++

# Ana’s $10 goes to Cy whichever evening entry comes last

Ana and Dev play only in the morning. Once the evening players
record their bill and fix their split, Ana should send $10 to Cy.
Keeping the earlier suggestion would switch both players’ recipients
even though all four balances are right.

## Story

Dev pays $20 for a court shared with Ana. Ana owes Dev $10.
Cy pays $20 for a court shared with Bo. Their evening agreement
lists only Bo by mistake.

## Rule

[Equal balances and member IDs](../../../design/settlement.md#recipients)
produce the same plan. Both pairings take two transfers. Ana has
the lower sender ID and Cy the lower recipient ID, so
[Ana pays Cy](../../../design/settlement.md#ties) and Bo pays Dev.

## Comparison

Only the order of the two evening entries changes in the [replays](cases.py).

| First evening entry | Before the other entry | After both |
| --- | --- | --- |
| Enter Cy’s bill | Ana pays Dev $10 and Bo pays Cy $20 | Ana pays Cy $10 and Bo pays Dev $10 |
| Include Cy in the split | Ana pays Dev $10 | Ana pays Cy $10 and Bo pays Dev $10 |

The [accepted lunch story](../../../scenarios/settlement/test_plans.py)
checks a tie created by a payment. I tried keeping an earlier transfer
in a tie after a new expense and, separately, after a change to an
agreement. All 40 accepted stories and 210 earlier research stories
passed each mistake. Each new story caught one in its last check.

## Limit

The four friends settle together in one Circle. Neither sender has
paid yet. At $22 for the evening court, Bo owes $11 and only the
original pairings would settle the group in two transfers.
