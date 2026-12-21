## 2026-12-20 · Research · Re-entering an earlier month

The [accepted example](../../../scenarios/splits/test_bill_dates.py)
rejects a second definition on the only date recorded for Rent.
I tried comparing an incoming split and date with only the most
recent definition. I also tried replacing the earlier definition on
a date collision when a later month already existed.

Both changes passed the 40 accepted stories and both accepted
the duplicate in `splits.correct_middle_month`. On the rules API
the first mistake left two definitions on October 1. The second
restored Jo’s share to $500, making everyone appear settled.
The model rejects the attempt and preserves the $600 share.
