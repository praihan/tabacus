+++
status = "open"
areas = ["expenses", "settlement"]
+++

# A one-cent edit can leave Cy forwarding $100

Four friends split a $400 cabin. Cy and Dev each paid $200. Ana sees
"pay Cy $100". Dev corrects the receipt to $400.01. Bo now sees "pay Cy $100".
Both send money before either records it.

**User expectations** - Each sender followed the suggestion they saw. They
might expect only a cent left to settle. This is a retrospective hypothesis.

**Product design** - The original pairings tie. After the edit, only swapping
recipients settles everyone in two transfers. Unrecorded payments are invisible.

**Implementation** - Cy receives $200 and owes Dev $100. Ana owes Dev a cent.
Reversing entry order gives the same result for those payments. If both
follow the original plan, only the cent remains. If Bo records first and Ana
uses the updated suggestion, everyone settles. [Four replays](cases.py)
verify the payments and suggestions. Who saw which plan is part of the story.

**Open question** - When a member returns to a suggestion and the recipient
has changed, should Tabacus call out the change? A warning could help before
money moves. It cannot detect a transfer already made outside the app.
See the [timing comparison](notes.md).
