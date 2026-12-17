+++
kind = "surprise"
example = "tickets.scheduled_and_refreshed"
control = "tickets.keep_scheduled_recipient"
+++

# Bo’s scheduled payment and Ana’s new instructions leave Cy forwarding $100

Two equally short plans can have different costs once a member has scheduled a
transfer outside the app.

## Story

Dev paid $100 for Ana’s ticket. Cy paid $200 for Bo’s. Bo pays Cy half and schedules
the rest. Ana checks whom to pay before the bank sends it.

## Expectation

An independent agent expected Ana to pay Dev and Bo’s bank to pay Cy.

## Rule

Both pairings now take two transfers. The member-ID tie-break selects Ana paying Cy.
[Settlement](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

## Comparison

If Ana follows the new instruction, Cy must forward $100 to Dev after Bo’s bank pays.
If Ana pays Dev, everyone settles directly. [Replays](cases.py) · [Notes](notes.md)

## Limit

The schedule is external. Tabacus sees only recorded payments.
