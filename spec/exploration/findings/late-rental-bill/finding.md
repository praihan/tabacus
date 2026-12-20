+++
kind = "surprise"
example = "gear.original"
control = "gear.refresh"
+++

# After a late rental bill the club can send $245 in eight payments or three

Finishing the first list and then paying for gear takes eight
transfers. Nobody would overpay. Yet even one of the five old
instructions costs the group two extra payments compared with
checking again.

## Story

Four skiers share a $190 order of passes. Dev, Eli and Flo cover
$85, $95 and $10. Gus pays his $20 to Dev as suggested. Then Flo
remembers the rental bill she paid for Ana, Bo and Cy at $25 each.

The friends still have the first list. Every amount on it fits both
what the sender owes and what the recipient can collect.

## Rule

The [fewest payments](../../../design/settlement.md#plans) now means
one per skier still in debt. Each amount matches just one credit.
All three skiers have to switch recipients to finish in three.

| Skier | Remaining pass instructions | After Flo records the $75 |
| --- | --- | --- |
| Ana | $5 to Dev and $55 to Eli | $85 to Flo |
| Bo | $60 to Dev and $10 to Flo | $95 to Eli |
| Cy | $40 to Eli | $65 to Dev |

## Comparison

In all [four replays](cases.py), the same people send and receive
the same totals. Gus’s $20 is already on record.

| What the club does next | More transfers | Money moved |
| --- | ---: | ---: |
| Finish the first list and pay Flo $25 apiece | 8 | $245 |
| Check the new list together | 3 | $245 |
| Ana sends Dev $5, then everyone checks again | 5 | $245 |
| Keep every original recipient and agree on new amounts | 5 | $245 |

[Each of the five old instructions](notes.md) leaves four payments
to make if it goes first. That holds even for the smallest one.

## Limit

The friends record the rental before anyone except Gus pays.
They can coordinate which list to follow. The first route follows
the [expected response to a late expense](../../../design/settlement.md#late-expenses-and-corrections)
literally. Combining Bo’s two transfers to Flo would save one.
