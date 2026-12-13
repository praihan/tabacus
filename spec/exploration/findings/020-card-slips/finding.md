+++
status = "open"
priority = "routine"
areas = ["expenses", "payments", "settlement"]
+++

# Both card slips belong to the same $90 dinner

Maya pays $70 and Jo pays $20 for a dinner shared equally with Leo. Maya
and Jo each enter the full $90, each naming themselves as payer. The
group now asks Leo to reimburse Maya $30 and Jo $30.

**Member expectation.** A fresh model given both entries and both card
slips expected Maya to collect $40, Jo to owe $10 and Leo to owe $30.
It wanted one $90 dinner crediting both people for what they paid, and
would check the slips before sending money.

**Design.** One expense can retain both merchant contributions while
splitting the charge three ways. A sole payer gets credit for the full
saved price. An expense’s ID distinguishes it from other records in its
Circle. [Expense rules](../../../tabacus-rules-of-engagement.md#expense)

| Correction | What members see |
| --- | --- |
| Zero only Jo’s entry | The group total is $90 again, but Jo still owes Maya $30. Her $20 card payment is missing. |
| Also put the $70 and $20 contributions on Maya’s entry | Jo owes Maya $10. Leo owes Maya $30. |
| Correct each entry to its own card amount | Jo owes Maya $10. Leo owes Maya $29.99 because each entry rounds separately. |
| Leo first pays both $30 suggestions, then both slips are restored on one receipt | Jo owes Maya $10 and returns $30 to Leo. Both of Leo’s payments remain recorded. |

Across all 8,999 positive cent allocations of $90 between the two cards,
Leo could collect $30 once the single receipt was restored. With these
member IDs, using two expenses increased Leo’s credit by a cent in 6,000
allocations. [Cent-by-cent comparison](../../experiments/card_slips.py)

Two same-day $45 pizza purchases are also a control for a duplicate
warning. Two entries with the same amount, payer, date and shares ask Jo
and Leo for $30 each. If there was only one purchase, the correct amount
is $15 each. A fresh model given two real orders would check both receipts
and keep both entries. Casebook can reproduce either outcome after a
correction, but the initial ledger alone cannot distinguish the stories.

**Recommendation.** Keep this as routine coverage for reconciling a
multi-payer receipt. The checks use a correction to zero for the extra
charge. One receipt and two real card charges are facts of the story.
The replays check the amounts, shares, balances and recorded transfers.
[Four cases](cases.py)
