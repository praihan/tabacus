+++
kind = "surprise"
example = "settlement.cabin.mixed_suggestions"
control = "settlement.cabin.original_suggestions"
+++

# A one-cent edit can leave Cy forwarding $100

Ana and Bo see different versions of the plan. Both pay Cy $100,
so he receives twice what he can keep.

## Story

Four friends split a $400 cabin. Cy and Dev each paid $200. Ana sees “pay Cy $100”.
Dev adds a cent. Bo now sees “pay Cy $100”. Both send before either records it.

## Expectation

In retrospect, the senders might have expected just a penny left to settle.

## Rule

After the edit, the only [two-transfer plan](../../../design/settlement.md#plans)
swaps recipients. Keeping the original recipients takes one more payment.

## Comparison

The [cabin replays](cases.py) separate the effect of recording order
from the instructions each buyer follows. Mixing plans leaves Cy owing
Dev $100 and Ana owing Dev 1¢. Keeping both original recipients leaves
only the penny.

In `club.three_lists` two penny corrections to the card slips leave
prices and shares unchanged. Three buyers each see Dev as their
recipient. Dev receives $300 and must forward $199.99. Using the
[final list together](notes.md) settles everyone in three payments.

In `prints.flo_last` only Flo uses a screenshot. The other five
buyers check as they pay, and everyone records each transfer
immediately. A $1 correction between Gus and Hal leaves Ivy
forwarding $119. Moving Flo to the front in `prints.flo_first` drops
the [total from $569 to $450](notes.md). Both take seven transfers.

## Limit

The ledger records the payments. It cannot establish which plan anyone
saw or whether a warning would have arrived before they paid.
