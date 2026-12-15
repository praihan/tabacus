+++
areas = ["settlement", "payments"]
kind = "surprise"
expectation_source = "independent"
example = { story_id = "picnic.busiest_diner_sends_three", event = 7, member_id = 7 }
control = { story_id = "picnic.two_each_means_gia_receives_three", event = 7, member_id = 7 }
+++

# If each diner sends twice, Gia must reconcile three payments

Ana, Bo and Cy each order a $50 picnic box. Dev, Eli and Fay advance $20 each and Gia
advances $90.

## Expectation

The model proposed six payments and allowed one diner to send three.

## Rule

The minimum number of payments counts each transfer once regardless of who handles
it.
[Settlement](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions)

## Comparison

In the suggested six, Ana sends three and Gia receives two. With two sends per diner,
Gia reconciles three receipts instead. [Replays](cases.py) · [Notes](notes.md)

## Limit

Counting sends and receipts measures workload only if each takes comparable effort.

## Takeaway

Evening out the diners’ work shifts an extra incoming transfer to Gia.
