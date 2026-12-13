+++
status = "open"
areas = ["expenses", "splits", "payments"]
+++

# Fixing one dinner can expose $105 of payments for a $30 correction

Maya pays $90. Jo and Leo each reimburse her $30 for a one-off dinner
entered as shared three ways. The house later agrees Jo did not attend.
Only Maya and Leo should each bear $45. The restaurant charge is correct.

**Member expectation.** A fresh model expected Jo to get back $30,
either from Maya after Leo sends Maya another $15, or as $15 each from
Maya and Leo. It wanted to update the guests on this receipt and keep the
original merchant charge and both recorded reimbursements.

**What can be replayed.** The written rules describe expense editing.
The current rule and Casebook APIs can correct a saved charge or a dated
split definition. Neither exposes a direct change to the guests on a
saved one-off expense. Zeroing the old charge and entering a replacement
can express the new balances. Those are two separate accepted changes.
[Rules](../../../tabacus-rules-of-engagement.md#dates-and-corrections) · [Supported changes](../../../tabacus_rules/groups.py)

| When members act | Bank transfers after the original reimbursements |
| --- | --- |
| Finish both changes before paying | Maya sends Jo $15 and Leo sends Jo $15. **$30 total.** |
| Zero the old expense and pay the current suggestions before entering its replacement | Maya returns $30 to Jo and $30 to Leo. Leo then pays Maya $45. **$105 total.** |
| Enter the replacement and pay before zeroing the old expense | Leo sends Maya $45 first. Maya then returns $30 to each original sender. **$105 total.** |
| Dinner originally used a named agreement specific to that receipt | One edit preserves the $90 expense and produces the two $15 suggestions. |

**Review question.** Should the rules runner support changing a one-off
receipt’s participants in a single saved edit? Following the intermediate
suggestions moves an extra **$75** here. The cases assume the household
acts between the two saves. App form behavior is outside these replays.
[Four cases](cases.py)
