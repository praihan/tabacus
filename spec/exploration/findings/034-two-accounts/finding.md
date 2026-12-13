+++
status = "open"
areas = ["groups", "payments", "settlement"]
+++

# Returning Saturday’s $60 leaves Maya short even though both Circles show settled

Maya buys Jo a $60 lamp in Home and a $60 microphone in Studio. On Friday
Jo sends her $60 for the lamp and records it in Home. Maya sees the deposit
without a note and records it in Studio. They compare statements on Saturday.
Only one transfer came through on Friday. Jo sends the second $60 for the mic.

**Member expectation.** Before replay, a fresh model expected them to be
square. It would keep both purchases and Friday’s Home entry, remove the
mistaken Studio copy and record Saturday’s payment once in Studio.

| What they record | What the app shows | Net cash Maya received |
| --- | --- | ---: |
| Friday’s one payment in both Circles | Both settled | $60 |
| Add Saturday’s real payment in Studio | Maya owes Jo $60 in Studio | $120 |
| Maya follows that suggestion and records the return | Both settled again | $60 |

**Control.** Counting Friday only in Home leaves Studio asking Jo for $60.
Saturday’s payment settles it without a return. This is a separate history.
The [written duplicate example](../../../tabacus-rules-of-engagement.md#dates-and-corrections)
allows deletion. The runner cannot delete the Studio copy. Here the intended
Circle matters when choosing which entry to remove.

**For review.** Before returning a possible overpayment, would it help the
two members to compare the dates and recorders against their deposits?
Even using the same payment ID in both Circles succeeds. A retry within Home
is rejected. IDs identify local entries. Only the bank statement in the
story establishes how many transfers happened. With two genuine Friday
deposits instead, the very same entries would justify returning Saturday’s
$60. [Three observed replays](cases.py) · [Payment rule](../../../tabacus-rules-of-engagement.md#payment)
