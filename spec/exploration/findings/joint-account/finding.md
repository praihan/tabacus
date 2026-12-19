+++
kind = "ambiguity"
example = "joint.receipt"
control = "joint.funding"
+++

# One transfer from a joint account reverses who owes $30

Jo and Sam each supply $60 for a single $120 transfer to Maya.
Crediting Jo as the sender leaves Sam owing Jo $30. Crediting the
people who supplied the money leaves Jo owing Sam $30.

## Story

Sam buys Jo a $30 lamp. Maya spends $180 on groceries for all three
roommates. Jo and Sam each deposit their $60 grocery share in a joint
account. Jo initiates one transfer to Maya. The receipt names Jo.
Maya records what she received in the household Circle.

## Expectation

An independent agent expected one payment crediting Jo and Sam $60
each. That would settle groceries and leave Jo owing Sam for the lamp.
It was unsure whether a payment can have two contributors.

## Rule

The [payment rule](../../../design/rules-of-engagement.md#payment)
calls for the actual sender, recipient and amount intended for the
group. Here the receipt identifies the person who sent the money.
The household knows who supplied it. The rule does not explain how
to record those two facts together.

## Comparison

In the [replays](cases.py) Maya settles whether she records one $120
payment from Jo or two $60 payments from Jo and Sam. The remaining
$30 changes direction.

If Maya supplied the second $60 herself, recording just Jo’s $60
leaves Sam paying Maya $30. Maya cannot record a payment to herself.

## Limit

Each [payment record](notes.md) allows one sender. The two-entry
version represents the roommates’ allocation of a single transfer.
The stories supply the deposits and receipt separately.
