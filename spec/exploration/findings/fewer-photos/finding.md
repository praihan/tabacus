+++
kind = "surprise"
example = "archive.twenty_five"
control = "archive.twenty_six"
+++

# Moving a photo from Bea to Ada leaves Bea owing Ada a penny

Bea’s agreed share drops from 45% to 44.99%. Ada’s rises from 5%
to 5.01%. Their rounded costs move in the opposite directions.

## Story

Dev pays $17.49 for storage and $17.99 for backup of the same 10,000
family photos. Everyone reimburses him by photo count. The family
then corrects two mistakes. One photo counted for Bea belongs to Ada.
Another 25 counted for Dev belong to Cal.

## Expectation

After a search found the example, an independent agent given the
family story expected Cal to pay Dev 9¢. It initially expected the
single photo to make no difference, then predicted the extra penny
from Bea to Ada if each bill used largest remainders.

## Rule

The [agreement correction](../../../design/rules-of-engagement.md#dates-and-corrections)
recalculates both bills. Each [awards leftover cents](../../../design/rules-of-engagement.md#expense)
separately. The earlier payments still count.

| Person | Storage before → after | Backup before → after | Already paid Dev |
| --- | ---: | ---: | ---: |
| Ada | 88¢ → 87¢ | 90¢ → 90¢ | $1.78 |
| Bea | $7.87 → $7.87 | $8.09 → $8.10 | $15.96 |

## Comparison

The [replays](cases.py) keep the single photo correction. With 25
photos reassigned to Cal, only Bea paying Ada 1¢ and Cal paying Dev
9¢ clears all four balances in two payments. With 26 instead, Cal
alone pays Dev 10¢.

## Limit

No remainder ties occur. Both sides of the penny payment run against
the change in their percentages. For one shared agreement that takes
[at least four people and two bills](notes.md).
