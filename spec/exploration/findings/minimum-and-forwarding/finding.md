+++
kind = "surprise"
example = "kits.seven"
control = "kits.eight"
+++

# Saving one payment on a $160 order moves an extra $119.92

Four buyers each owe $40. With a $1 minimum, Ada sends $79.97 in
one of the cheapest seven-payment plans. An eighth transfer lets
everyone send exactly $40.

## Story

Three organizers advance $39.99 each. Jay covers $40.03. Cal and Dee
each send Jay $40. Jay passes the excess $39.97 to Ada, who now has to
send that money along with her own share.

## Rule

[Suggestions](../../../design/rules-of-engagement.md#balances-and-settlement-suggestions)
minimize direct payments. The friends impose an external $1 minimum
and allow money to pass through other people. Tabacus records the
transfers they choose.

## Comparison

In [`kits.seven`](cases.py), Ada pays Bea $39.98 and Gus $39.99.
Bea sends $79.98 to the last two organizers. The group moves $279.92.
In `kits.eight` each buyer pays two organizers directly and the group
moves $160. [Checking every seven-payment route](notes.md) establishes
the lower bound on money moved.

Sometimes **no direct plan works**. For $11.92 in club badges,
six payments move at least $13.91. A seventh lowers that to $12.92.
Raise the price by a penny and six direct payments work.

## Limit

These examples allow whole cents above the minimum and assume forwarded
funds arrive before anyone spends them. If every unsettled member owes
or can collect at least $3, [a direct plan always exists](notes.md),
though it may take more transfers.
