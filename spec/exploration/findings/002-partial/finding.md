+++
status = "resolved"
areas = ["payments", "settlement"]
+++

# Bo pays half and Ana's $10 changes destination

Dev covered Ana's $10 coffee order. Cy covered Bo's $20 lunch. Tabacus tells
Ana to pay Dev and Bo to pay Cy. Bo sends Cy $10 now and plans to pay the rest
later. Ana checks again. Her $10 now goes to Cy, and Bo's remaining $10 goes to Dev.

**User expectations** - "Why did my payment change when Bo paid part of his
own lunch?" The explorer expected the same recipients. No independent user
prediction was collected for this pilot.

**Product design** - Now both senders owe $10 and both recipients can collect
$10. Both pairings take two transfers. The member-ID tie-break favors Ana paying Cy.

**Implementation** - Paying $10 switches both recipients. Paying $9 leaves
the original pairings in place, as does paying the full $20 for Ana's transfer.
If Ana pays Dev after Bo's half payment, Bo can finish paying Cy and settle the group.

**Review outcome** - Use the existing tie-break after Bo's partial payment.
The owner judged the added dependence on earlier suggestions too costly for
the benefit of keeping Ana's recipient steady. [Decision D001](../../decisions/D001-partial-payment-ties.md)
