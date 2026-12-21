+++
kind = "coverage"
example = "groups.rent_terms_stay_in_their_circle"
+++

# Correcting the apartment rent shouldn’t leave another $50 due for the studio

Maya owes Jo $150 in each Circle. Paying the studio’s $150 clears
that Circle alone. Reusing the apartment agreement in Studio would
leave Maya with another $50 to pay there.

## Story

Both Circles use the same IDs for their October rent agreement.
Maya pays $900 for the apartment and Jo pays $300 for the studio.

Jo pays her $450 half at Home. They correct Home’s agreement so Jo’s
share is only $300. Maya now owes Jo $150 there. She also owes Jo
half of the unchanged studio rent.

## Rule

[Circles settle independently](../../../design/groups.md#membership).
Each [named split](../../../design/splits.md#agreements) belongs
to its own group. [Payment IDs](../../../design/payments.md#duplicates)
can repeat across Circles.

## Comparison

The [accepted two-Circle stories](../../../scenarios/groups/test_opposite_debts.py)
reuse an expense ID but give the two agreements different split IDs.
All 40 accepted and 210 earlier research stories passed when I simulated
looking up the latest weights by split and definition IDs alone.

The [rent story](cases.py) caught the error after Maya paid Studio.
Recalculating with Home’s weights raised her studio share from $150
to $200. A separate mistake that rejected payment IDs already used
in another Circle blocked that same payment. All 40 accepted stories
missed that mistake too.

In `groups.studio_member_only`, Maya rents two desks and Jo and
Lee rent one each at Studio. Home has only Maya and Jo. The very
same agreement must fail there, leaving its ID available for the
correct halves. Silently dropping Lee would keep a two-to-one
split at Home and put only $300 of the $900 apartment bill on
Jo. She owes $450.

## Limit

The reference model keeps both agreements separate. The two payments
are real transfers in opposite directions with the same local ID.
