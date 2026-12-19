+++
kind = "ambiguity"
example = "rail.two_spots"
control = "rail.one_spot"
+++

# Jo’s guest spot owes her account $70

A dinner for “everyone” counts Jo twice if she joins before claiming
her guest spot. Fixing the split leaves $60 due between her IDs.
Adding their balances without fixing dinner leaves Jo owing $20.

## Story

Maya covers Jo’s $120 train fare. Lee records Jo handing Maya $60
in cash under Jo's guest ID. Jo later uses her account to enter a
$60 pass she bought for Maya. Maya pays $120 for dinner. Lee and
Jo each send her $40. There are three travelers. Jo now finds her
original invitation.

## Expectation

An independent agent expected everyone to be settled. It also
predicted the extra $20 if four spots shared dinner. It was unsure
whether an existing member could claim a guest spot and what would
happen to earlier splits.

## Rule

[Claiming an NPC spot](../../../design/rules-of-engagement.md#groups-and-members)
keeps its ID, payments and balance. An [equal split for everyone](../../../design/rules-of-engagement.md#named-split-definition)
includes NPCs. The rules leave open how to handle an account that
already has its own ID and history in the same Trip.

## Comparison

The [replays](cases.py) keep all three transfers totaling $140.

| How Jo is represented | Result |
| --- | --- |
| Two spots, four equal portions | Guest Jo owes $90. Her account collects $70, Maya and Lee $10 each. |
| One ID, three equal portions | Everyone settles. |
| One ID, both of Jo’s portions preserved | Jo pays Maya and Lee $10 each. |

Editing just the dinner agreement to include Jo’s account once
settles Maya and Lee. [No dinner split](notes.md) can clear the
guest spot's remaining fare.

When two portions are intentional, combining IDs can still change
rounding on each bill. In the [two-order comparison](notes.md), keeping
one ID leaves Jo paying a penny, keeping the other leaves her collecting
a penny, and no fixed two-person ratio preserves settlement.

## Limit

The [model](../../../README.md#scope-and-disagreements) uses fixed Circle
members and explicit splits. These are alternative histories. They
cannot establish whether Jo could claim a second spot or how a claim
would change past bills. Jo never sends herself money.
