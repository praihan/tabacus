+++
status = "open"
areas = ["splits", "payments"]
+++

# Starting a one-day exception can prompt a $90 return when only $30 is due

Maya pays $60 for each of three dinners, Saturday through Monday. Jo sends
her $90 for three half shares. On Tuesday they remember Maya treated Jo on
Saturday. The other dinners still follow their ordinary Meals agreement.

**Member expectation.** A fresh model expected Maya to return $30 or
carry it forward if both agreed. It expected Jo’s $90 bank transfer and
the two ordinary dinners to stand.

| How the two dated changes are entered | What members see |
| --- | --- |
| Make Saturday Maya-only first | All three dinners recalculate. If Maya returns the suggested $90 now, restoring Sunday’s usual terms asks Jo to send $60 back. |
| Restore Sunday’s ordinary terms first | Everyone stays settled at the first save. Entering Saturday’s exception then asks Maya to return $30. |
| Enter Saturday first but wait for both saves before paying | The same $30 return settles both members. |

**Design.** A definition applies until the next one starts. Setting the
Sunday boundary first protects the later bills even if someone pays after
every save. This tests the suggestions the ledger exposes. Sending the
money between saves is a choice in the story. [Dates and corrections](../../../tabacus-rules-of-engagement.md#dates-and-corrections)

**What “back to usual” preserves.** In a four-dinner variation the ordinary
deal turns out to have been two shares for Maya and one for Jo all along.
A second fresh model expected correcting the December agreement to give
Jo $30 back. Correcting that definition alone updates Friday and gives Jo
only $10. Sunday’s restored copy still charges her $30 per meal. Updating
the copy restores the full $30 credit. If Saturday was a one-off from the
start, correcting the ordinary agreement once suffices. [Five replays](cases.py)

**Review question.** Would a date range for an exception, or a preview of
which billed meals will change, help members record a past treat without
temporarily reopening later meals?
