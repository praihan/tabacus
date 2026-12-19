+++
kind = "ambiguity"
example = "rent.away"
control = "rent.at_home"
+++

# At the same instant, Jo could owe $200 or collect $200

Jo enters the rent on November 1 where she is. At home it’s still
October 31. The default bill date determines which agreement applies.

## Story

Maya and Jo split rent equally through October. Starting November 1,
Jo covers 30%. Jo sends Maya $800 in advance. Maya pays $2,000 at
10:30 pm on October 31 at home (UTC−7). Jo is away (UTC−4) and enters
the bill immediately at 1:30 am on November 1.

## Expectation

Before replay an independent agent thought Maya might expect her
card’s October 31 date to apply and Jo might accept November 1 on her
local clock. It also distinguished the month being paid for from the
date money changed hands.

## Rule

The [bill date](../../../design/member-experience.md#bill-date) defaults
to the entry date. The [saved date](../../../design/rules-of-engagement.md#dates-and-corrections)
selects the agreement. The default time zone remains open.

## Comparison

The [replays](cases.py) change only the saved date. Both check the
same recording instant using the other clock’s offset.

| Calendar | Jo’s share | After the $800 advance |
| --- | ---: | --- |
| Away, November 1 | $600 | Jo collects $200 |
| Home, October 31 | $1,000 | Jo pays $200 |

## Limit

The model requires an explicit date. The replays supply both inputs
and leave the intended date and form behavior open.
