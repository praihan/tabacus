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
If both follow the original plan, only the cent remains. Casebook verifies the
recorded payments and suggestions. Who saw which plan is part of the story.

**Recommendation** - Investigate whether a changed plan deserves a warning.
Keeping the original pairings would require a third transfer. A warning still
cannot detect money that has moved outside the app.
