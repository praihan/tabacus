+++
kind = "surprise"
example = "tour.delayed"
control = "tour.immediate"
+++

# Delayed payments move $1,301 for $601 of theatre tickets

Hal paid $100 for a seat. Ana and Bo each send him $100, so he has
to pass $100 on. Five organizers end up forwarding $700 even though
every buyer pays exactly their share.

## Story

Six buyers owe six organizers $100 each. Dev also owes Gil a $1 fee.
Ana queues her payment to Hal. Before it arrives, Dev sends Gil a $1
test payment. Bo now sees Hal on his list and sends him $100 too.

## Rule

[Settlement suggestions](../../../design/rules-of-engagement.md#balances-and-settlement-suggestions)
use recorded payments. Every $100 transfer followed a current suggestion
when queued. Some arrive after the recipient has already been paid.

## Comparison

The [replays](cases.py) keep the buyer order and the $1 test fixed.

| When transfers arrive | Payments | Total sent | Organizers forward |
| --- | ---: | ---: | ---: |
| Immediately (`tour.immediate`) | 7 | $601 | $0 |
| At most one other payment first (`tour.one_between`) | 12 | $1,101 | $500 |
| Up to three others first (`tour.delayed`) | 14 | $1,301 | $700 |

In the last replay, Hal forwards his extra $100 to Kim. She also
receives money from Jo and Flo, so she has to pass on $200 herself.

Even one pending payment can force someone to forward money.
In `equipment.penny_short`, Bo sends Cy $19.99 of a suggested $20.
Every shortest plan now directs Ana to Dev, who is already expecting
Bo’s scheduled $99.99. Paying one cent more or less avoids the clash.

## Limit

The schedule is external. Each sender has at most one pending payment.
For these six seats, posting in submission order caps the total at
$1,101. [Larger orders](notes.md#submission-order-alone-does-not-prevent-doubling) can exceed twice the price even in
order. If payments can overtake one another and both group size and
delay can grow, [no fixed multiple of the price bounds the total](notes.md#why-the-ratio-can-grow-without-bound).
