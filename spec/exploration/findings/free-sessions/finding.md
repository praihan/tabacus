+++
kind = "coverage"
example = "studio.named"
control = "studio.one_off"
+++

# Two free sessions can block a date change worth $100

The rules block moving the original agreement because it would
leave two $0 bills uncovered. Adding a new agreement on the same
proposed date keeps those bills covered and leaves Jo owing $100.

## Story

Maya and Jo use a named split for studio bookings. They share equally
from December 1, including two free sessions that day. From December 2
Jo covers a quarter. Maya pays $400 on December 8 and Jo repays $100.

They consider moving the original 50/50 definition to December 8.
That would leave December 2 as the earliest start date.

## Rule

[Dates and corrections](../../../design/rules-of-engagement.md#dates-and-corrections)
require every undeleted bill using that split to retain a valid
definition. A free session is still a bill. A blocked change must
identify both affected sessions and leave the old ledger intact.

## Comparison

The [replays](cases.py) test the proposed dates in separate histories.

| Story | What happens |
| --- | --- |
| `studio.named` | Both December 1 sessions are rejected individually. |
| `studio.one_off` | Both sessions can use one-off equal shares. |
| `studio.add_renewal` | Keeping the original terms and adding December 8 raises Jo’s share to $200. Her $100 transfer still counts. |

The [accepted backdated bills](../../../scenarios/splits/test_bill_dates.py)
cost $100 each. Only the named-session replay catches a [free-bill exception](notes.md)
that passed all 40 accepted stories.

## Limit

The model cannot move an existing definition. Blocking one edit, naming
both bills together and preserving the settled ledger remain untested
as a single operation.
