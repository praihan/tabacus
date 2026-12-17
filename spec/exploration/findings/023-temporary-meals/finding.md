+++
kind = "surprise"
example = "meals.pay_after_exception_first"
control = "meals.wait_for_both_dated_changes"
+++

# Starting a one-day exception can prompt a $90 return when only $30 is due

The treat affects later dinners until the original terms resume. Paying in between
moves an extra $120.

## Story

Jo pays Maya $90 for half of three $60 dinners. They remember that Saturday was
Maya’s treat.

## Expectation

An independent agent expected a $30 return or an agreed credit.

## Rule

A Saturday exception continues until the next definition. [Named
splits](../../../tabacus-rules-of-engagement.md#named-split-definition)

## Comparison

After the first change Jo can collect $90, then must return $60 if paid. Restoring
Sunday’s terms before settling leaves $30 due. [Replays](cases.py)

## Limit

The extra transfers require someone to act between saves.
