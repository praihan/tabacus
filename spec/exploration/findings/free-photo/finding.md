+++
kind = "surprise"
example = "archive.all_switch"
control = "archive.none_switch"
+++

# Adding one free photo changes whom all four buyers pay

Gus owes nothing for adding one photo to the archive. Each original
buyer’s share changes by a penny. To settle in four payments, every
buyer must now pay the other cardholder.

## Story

Eli and Fran put $49.99 and $50 on their cards for 40,000 photos.
Before anyone reimburses them, Gus adds his photo to the agreement.

| Owner | Photos | Before | After |
| --- | ---: | --- | --- |
| Ada | 750 | $1.87 to Eli | $1.88 to Fran |
| Bea | 1,250 | $3.12 to Eli | $3.13 to Fran |
| Cal | 18,000 | $45 to Eli | $44.99 to Fran |
| Dee | 20,000 | $50 to Fran | $49.99 to Eli |
| Gus | 1 | Outside the split | $0 |

## Rule

[Recalculating the split](../../../design/rules-of-engagement.md#expense)
moves the two leftover cents from Cal and Dee to Ada and Bea. Dee used
to cover Fran's $50 exactly. If she paid Fran $49.99 now, nobody else
could supply the last penny without splitting a payment. So Dee must
pay Eli and everyone else must pay Fran. No tie-break can prevent it.

## Comparison

With 749 photos for Ada instead of 750, the opening payments are the
same, but including Gus leaves all four intact. The [replays](cases.py)
check the shares and recipients in both cases.

## Limit

The price and counts matter. [Reallocating after excluding zero shares](notes.md)
would miss every change here even though all 40 accepted stories passed
that experiment.
