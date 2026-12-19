+++
kind = "surprise"
example = "clubs.two_cents"
control = "clubs.one_cent"
+++

# Sending Cal 1¢ lets four friends settle both clubs. Sending 2¢ leaves two waiting.

Only Ada has money to start. A penny unlocks five payments totaling
$199.98. If she sends 2¢ or the full $50, Bo and Dee can each end up
waiting for the other to pay first.

## Story

Two clubs each spend $99.99. Each Circle initially suggests two
payments. The friends want to reimburse both clubs separately today.

| Circle | Purchase | First payment | Second payment |
| --- | --- | --- | --- |
| Band | Prints for Ada and Bo | Ada pays Cal $50 | Bo pays Dee $49.99 |
| Robotics | Parts for Cal and Dee | Cal pays Ada $50 | Dee pays Bo $49.99 |

## Expectation

For two $100 orders an independent agent expected one $50 to cover
four payments if one club could swap recipients. At $99.99 the two
initial payments in each Circle have different amounts. Neither
Circle can swap recipients and still settle in two payments.

## Rule

[Circles settle separately](../../../design/rules-of-engagement.md#groups-and-members).
The [shortest plan](../../../design/rules-of-engagement.md#balances-and-settlement-suggestions)
depends on current balances and member IDs. After a penny from Ada,
all four Band balances are $49.99 in magnitude. The tie-break now
pairs Ada with Dee and Bo with Cal.

## Comparison

In [`clubs.one_cent`](cases.py), Ada sends her remaining $49.99 to Dee.
Dee pays Bo, Bo pays Cal and Cal returns $50 to Ada.

After 2¢, Ada’s remaining $49.98 goes to Cal. When Cal returns $50,
Bo and Dee still owe each other $49.99 in separate Circles.
[Only a penny](notes.md) works if everyone sticks to current recipients.

In `clubs.cal_chooses_bo`, Ada pays the full $50. Cal then chooses
Bo for $49.99 despite the suggestion to pay Ada. They finish in five
payments too.

## Limit

Cash on hand is an external constraint. The friends record each
transfer immediately and can use it without fees or delay. Tabacus
allows [other recipients](../../../design/rules-of-engagement.md#payment).
The ledgers do not require the friends to wait.
