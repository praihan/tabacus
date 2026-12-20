+++
kind = "surprise"
example = "kits.full"
control = "kits.half"
+++

# Sending the full $40 leaves the group stuck over a penny

Four friends use a payment app with a $1 minimum. Every shortest
direct plan needs a penny transfer even though every opening balance
is at least $39.99 in magnitude.

## Story

Ana and Bo each buy a $40 tool kit. Cy covers $39.99 and Dev covers
$40.01. The friends want to settle exactly, with neither buyer sending
more than they owe and neither cardholder receiving more than they paid.

## Expectation

Before replay, an independent agent proposed four transfers. Ana would
send $20 to each cardholder. Bo would send Cy $19.99 and Dev $20.01.
It assumed that the payment app allows cents above $1.

## Rule

[Settlement suggestions](../../../design/settlement.md#plans)
minimize the number of direct payments. With three transfers, one buyer
has to send all $40 to one cardholder. Only Dev can take $40, leaving
exactly one cent for the other buyer to send Dev.

## Comparison

In [`kits.full`](cases.py) Bo pays Dev $40. Dev now needs a penny,
so no further direct payment can settle him. In `kits.half` Bo sends
$20 instead. The next three suggestions are $19.99, $20.01 and $20.
All four transfers meet the minimum. In `kits.forward` both buyers
pay Dev $40 and he passes $39.99 to Cy. That saves a payment but
moves $119.99 instead of $80.

The other [replays](cases.py) show why changing the amount alone
may not help.

- **Café** — Paying Ivy exactly what she is due takes away Ada’s
  only viable recipient.
- **Microphones** — A four-payment plan works, but every member
  ordering selects a four-payment plan containing a penny.
- **Popcorn** — No pair in any shortest plan can be used at any
  amount. Six transfers between [entirely different pairs](notes.md)
  work.

In `totes.listed` Cy sends Eli $124.99. Ana hands Eli the
last penny in person to finish that list. In `totes.sixty_five`
Cy sends Eli $65 first. Now every transfer is at least $44.99
and [nobody needs an extra payment](notes.md).

## Limit

The minimum belongs to the payment app. Only `kits.forward` allows
an intermediary. The suggested plan works with unrestricted cents.
