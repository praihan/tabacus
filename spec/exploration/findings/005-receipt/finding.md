+++
status = "open"
priority = "routine"
areas = ["expenses", "settlement"]
+++

# Both housemates paid half. Does either still owe a cent?

Maya and Jo buy dish soap and laundry detergent for $4.99 each. Both items
are shared equally. Maya pays for the soap and Jo pays for the detergent.
Each has paid half of the $9.98 receipt. Their Circle has no other entries.

**Member expectation.** Before replay, one fresh model given only the story
expected no transfer. It would enter the receipt once with both contributions.
For separate entries it would assign the $2.50 share to Maya once and Jo once,
so each person's total share would still be $4.99.

**Design.** Members choose what to enter as an expense. Each equal split
assigns its tied cent to the lower member ID. Nothing carries the first
item's rounding into the second. [Expense rule](../../../tabacus-rules-of-engagement.md#expense)

| Same $9.98 at checkout | Maya's total share | Jo's total share | Suggested payment |
| --- | ---: | ---: | --- |
| One receipt, both contributions | $4.99 | $4.99 | None |
| Two entries, Maya has the lower ID | $5.00 | $4.98 | Maya pays Jo 1¢ |
| Two entries, Jo has the lower ID | $4.98 | $5.00 | Jo pays Maya 1¢ |

At $5 per item, both are settled even with separate entries. A further 40
Casebook runs compared both entry styles at $4.99 and $5 for every even basket
size from 2 through 20, alternating payers. Only the itemized $4.99 baskets
produced a suggestion, from 1¢ to 10¢. These are suggested transfers. Neither
housemate recorded a payment. [Four cases checking observed behavior](cases.py)

**Recommendation.** Consider this for routine coverage. If both items share
the same agreement, one expense preserves the exact household split and both
contributions. The tradeoff is losing the separate per-item share breakdown.
