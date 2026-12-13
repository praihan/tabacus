+++
status = "resolved"
priority = "routine"
areas = ["settlement"]
+++

# Jo can pay the second housemate first

Maya covered $30 of supplies for Jo and Leo covered $20 of groceries for Jo.
Jo pays Leo first, although Maya appears first on the list.

**User expectations** - Jo can choose either order and expects Maya's $30
to remain due. This is a retrospective prediction.

**Product design** - Members can follow suggested transfers in any order.

**Implementation** - Leo settles. Jo still owes Maya $30, then everyone settles.

**Outcome** - [Accepted in the Casebook](../../../scenarios/settlement/test_payment_order.py).
This catches a mistake where Tabacus treats the first suggestion as the
required next step. See the [review notes](notes.md).
