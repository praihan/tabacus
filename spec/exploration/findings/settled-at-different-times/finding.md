+++
kind = "coverage"
example = "lamps.paint_last"
control = "lamps.paint_first"
+++

# Switching Circles shows Jo two zero balances that never held together

At the marked payment, Home is settled and Jo still owes $60 in
Studio. Choosing Studio in the research viewer shows $0. Returning
to Home also shows $0. In this replay Jo owes at least $60 somewhere
after every entry.

## Story

Maya buys lamps for Jo at home and paints for her studio. Both bills
show $60. Jo pays $60 for each. Three edits have the same timestamp.
Jo records her lamp payment, Maya corrects the lamp price to $120
for the pair, then Maya records Jo’s paint payment in Studio.

## Rule

[Each Circle settles separately](../../../design/rules-of-engagement.md#groups-and-members).
[Casebook](../../../casebook/README.md) also records the order of
attempts across a story. Its `at_focus()` gives every Circle’s
snapshot immediately after the marked attempt.

## Comparison

In [`lamps.paint_first`](cases.py), Jo's paint payment comes first.
Both Circles are settled at the lamp payment. Every local snapshot
and timestamp matches the first replay. Only the interleaving differs.

The [viewer test](../../../tests/tabacus_tools/test_viewer.py)
checks the marked moment in Python. [Switching Circles](notes.md)
opens Studio's last event in both replays.

## Limit

Each screen is accurate for its own event. The discrepancy arises when
a reader treats both screens as snapshots of the same Casebook step.
The rules specify no shared clock across Circles.
