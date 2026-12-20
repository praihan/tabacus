+++
kind = "surprise"
example = "course.train"
control = "course.wait"
+++

# Jo’s $500 advance puts her train fare on Maya’s list

Maya is holding $500 to register Jo for a course. The Circle already
suggests she send $300 to Lee and $200 back to Jo. Paying Lee means
Maya will need $300 of her own to finish booking.

## Story

Lee buys Jo a $300 train ticket on Monday. On Tuesday Jo sends Maya
the $500 course fee. Jo records all of it in their Circle. Registration
opens on Friday. Maya then pays the organizer $500 for Jo.

## Expectation

Before replay I expected Maya to hold the full amount until Friday.
She might still expect Jo to pay Lee for the train.

## Rule

A [payment](../../../design/payments.md#recording) applies to the
Circle as a whole. Before registration, Jo’s $500 sent less her $300
fare gives her $200 to collect. Maya has received $500 and paid
nothing yet. She is the only person who [owes money](../../../design/balances.md#calculation).

Any positive amount applied on Tuesday reduces Jo’s outstanding
debt or clears it altogether. No part of this payment can be
recorded now while leaving Jo owing the full $300.

## Comparison

All [three replays](cases.py) start with the same advance and end
with Jo covering $800 in net costs.

| Maya before Friday | After booking | Transfers between members |
| --- | --- | ---: |
| Keeps the advance | Jo pays Lee $300 | 2 totaling $800 |
| Pays Lee $300 | Jo pays Maya $300 | 3 totaling $1,100 |
| Pays Lee $300 and returns $200 to Jo | Jo pays Maya a second $500 | 4 totaling $1,500 |

## Limit

The suggestions carry no deadline. A member who remembers what the
advance is for can wait. The extra transfers require acting before
the purchase. The ledger records the money sent but cannot reserve
it for a future bill.
