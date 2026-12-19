+++
kind = "coverage"
example = "tools.numbers"
control = "tools.labels"
+++

# The viewer can list a $100 return before either payment

Jo sends Maya $500, then $100. Maya returns $100. The timeline agrees
with Jo’s entries, but the viewer’s Payments list reverses all three.

## Story

Maya buys $500 of tools for Jo. All three transfers take place on
the same day. Jo enters them together, with payment IDs 3, 2 and 1,
in that order.

## Rule

[Entries on the same day](../../../design/rules-of-engagement.md#dates-and-corrections)
follow entry order, even when the recording times tie. The Casebook
[after filter](../../../casebook/declaration/vocabulary.py) also
uses acceptance order. Only Maya's payment follows entry 2.

## Comparison

The [replays](cases.py) check all three transfers in order, $700
moved, $100 from Maya after Jo's extra payment and no further payment
from Jo. Both end settled. Prefixing each ID with a letter restores
the order in the viewer’s [Payments list](notes.md).

The [accepted history story](../../../scenarios/groups/test_history.py)
checks IDs “z” and “a”. All 40 accepted stories also pass when we
simulate using the viewer’s order for Casebook payment lookups. The
numbered replay catches this at the $100 check.

## Limit

The Payments list has no explicit sort label. Only the separate
display check exposes the difference from the timeline.
