+++
kind = "ambiguity"
example = "payments.bank_confirmation_entered_again"
control = "payments.record_only_when_received"
+++

# Next Saturday’s bank transfer clears Jo’s balance today

Jo’s $80 debt disappears while she can still cancel the transfer.
When Maya records the receipt a week later, the ledger says Maya owes
Jo $80.

## Story

On December 12 Jo schedules an $80 shelf payment for December 19
and records it with that later date.

## Expectation

An independent agent expected $80 outstanding until the transfer cleared.

## Rule

The [payment rule](../../../design/rules-of-engagement.md#payment)
describes recording money when it changes hands. It leaves validation
of future payment dates open.

## Comparison

In the [replays](cases.py), Jo settles immediately on December 12.
Reusing the payment ID on December 19 fails. A new ID counts both
entries, totaling $160. Recording only the receipt settles the shelf
once.

## Limit

A later calendar date alone cannot establish that money has yet to
move. In UTC+13 a genuine payment can fall a day ahead of its UTC
recording date.
