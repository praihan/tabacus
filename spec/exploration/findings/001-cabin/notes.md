# Cabin review

## 2026-12-12 · Who sees the next suggestion?

Ana saw the original suggestion to pay Cy $100. Bo saw the same recipient
after Dev corrected the bill. Would recording one payment earlier prevent
Cy from having to forward the money?

| First entry | Other sender uses the earlier instruction | Other sender follows the plan after that entry |
| --- | --- | --- |
| Ana pays Cy $100 | Bo pays Cy $100. Cy owes Dev $100 and Ana owes Dev 1¢. | Bo pays Dev $100. Ana owes Dev 1¢. |
| Bo pays Cy $100 | Ana pays Cy $100. Cy owes Dev $100 and Ana owes Dev 1¢. | Ana pays Dev $100.01. Everyone settles. |

The [replays](cases.py) show that entry order alone leaves the same
obligations when both pay Cy. In the first row, Bo following the refreshed
plan produces exactly the entries of the original-plan control. The ledger
can verify the updated suggestions and transfers, but cannot distinguish
what Bo saw or when he sent the money that day.

After Bo records first, Ana's suggestion is the same as immediately after
the correction. A comparison against only the group's previous plan would
miss the change from Ana's perspective. If both have already paid, even a
warning on reopening the app would come too late.

[D001](../../decisions/D001-partial-payment-ties.md) concerns a tie between
equally short plans. Here, retaining the original recipients after the edit
would cost another payment. Whether to flag a changed recipient when someone
returns to a suggestion remains open.
