+++
kind = "surprise"
example = "cleaning.pay_between_edits"
control = "cleaning.wait_for_both_edits"
+++

# Fixing two swapped payers can send $60 out and straight back

Waiting for both payer corrections avoids sending $60 out and back.

## Story

Maya and Jo each paid one $60 cleaning bill. Both bills show the wrong payer. The
housemates correct them in two saves.

## Expectation

An independent agent would wait for both saves before paying.

## Rule

The first correction briefly credits one person for both visits. A payment made then
survives the second correction. [Dates and
corrections](../../../tabacus-rules-of-engagement.md#dates-and-corrections)

## Comparison

Acting between saves sends $60 one way and $60 straight back. Waiting requires no
transfer. [Replays](cases.py)

## Limit

Both paths assume the same two corrections. Payment timing is a member choice.
