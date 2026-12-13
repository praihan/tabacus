# Bank commitments and confirmed balances

Completed grids as of 2026-12-13 18:11 UTC, checkout based on `800c619`.

## One scheduled transfer

A bank payment is treated as a hypothetical completed transfer on a separate ledger. Compare the resulting suggestions with the actual, unchanged starting balances. Count an instruction as dependent on the pending money if it asks a current creditor to send money or asks someone to pay a current debtor. The two parties were respectively a debtor and a creditor before the instruction was scheduled. [Rail story](../findings/024-pending-excess/finding.md)

| Members | Balance magnitudes | Groups | Within both balances / exposed | Exceeded at least one balance / exposed | Those with multiple dependent transfers |
| ---: | --- | ---: | ---: | ---: | ---: |
| 4 | $10–$80 | 2,064 | 29,088 / 0 | 24,384 / 24,384 | 6,816 |
| 5 | $10–$50 | 5,100 | 67,680 / 0 | 78,840 / 78,840 | 30,120 |
| 5 | $10–$80 | 35,000 | 680,400 / 0 | 739,200 / 739,200 | 241,440 |
| 6 | $10–$40 | 15,200 | 253,560 / 0 | 292,080 / 292,080 | 121,760 |
| 6 | $10–$60 | 121,470 | 2,717,400 / 0 | 3,032,400 / 3,032,400 | 1,118,200 |
| 7 | $10–$30 | 18,914 | 352,800 / 0 | 426,300 / 426,300 | 204,750 |
| 7 | $10–$40 | 112,308 | 2,528,400 / 0 | 2,987,040 / 2,987,040 | 1,271,564 |
| 8 | $10–$20 | 5,796 | 115,920 / 0 | 135,520 / 135,520 | 71,568 |
| 8 | $10–$150 seeded sample | 240 | 20,803 / 0 | 22,107 / 22,107 | 6,454 |

A payer can safely reserve money up to their current debt and a payee up to their current credit in this comparison. All remaining suggested transfers are between members who really owe and members really due money. If the promise crosses either bound, a member changes sides in the hypothetical ledger. At least one projected transfer then depends on the missing cash. If all projected transfers happen first and the bank cancels, the entire promised amount is left due between the original pair.

## Two separate banks paying one recipient

Each of two different debtors schedules a payment that fits both their own debt and the recipient’s claim in isolation. The excess after both clear is exactly how much that recipient must forward. Other debtors remain debtors or settle, so the forwarding can go to another creditor. [Paired schedule experiment](shared_schedules.py)

| Members | Largest single balance | Groups | Promise pairs | Jointly exceed recipient’s claim | Recipient sends to multiple people | Most people to pay |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | $80 | 2,064 | 56,880 | 23,616 | 0 | 1 |
| 5 | $50 | 5,100 | 119,610 | 49,770 | 2,590 | 2 |
| 5 | $80 | 35,000 | 1,792,980 | 655,200 | 42,930 | 2 |
| 6 | $40 | 15,200 | 521,100 | 254,760 | 7,620 | 3 |
| 6 | $60 | 121,470 | 7,668,780 | 3,227,040 | 141,350 | 3 |
| 7 | $30 | 18,914 | 727,440 | 396,375 | 14,385 | 2 |
| 7 | $40 | 112,308 | 6,419,070 | 3,106,215 | 123,270 | 4 |
| 8 | $20 | 5,796 | 227,640 | 156,240 | 840 | 2 |
| 8 | $150 seeded sample | 240 | 197,473 | 69,467 | 6,885 | 5 |

Run `python -m exploration.experiments.pending_transfer 5 5 --replay` and `python -m exploration.experiments.shared_schedules 5 5 --replay` from `spec/`. The inputs are all labeled nonzero balances at $10 increments with at least two debtors and two creditors. Sample rows use the documented seed in the shared balance generator. A sample uses `--sample N`, where N is its group count. Each one-bank trial varies the amount through $10 above the larger of debt and credit. Marked bounds are completed runs, and the counts describe the tested inputs.

## Why checking only before and after can miss a change

For two proper installments toward original suggestions, compare none, just A, just B and both. In the book order, Cy’s $10 to Dev is present at both endpoints but costs an extra transfer if only Ana’s bank clears. With five members and $10–$50 nonzero balances in $10 increments, this occurred for 480 of 8,290 matching third-party instructions. A further 1,090 matching instructions disappeared in at least one intermediate plan but could still be sent while retaining its minimum total count.

After **one** proper installment clears, sticking to an unaffected original suggestion can add at most one transfer. The original list with the installment subtracted still works at its original length. Adding the installment back to any new plan costs at most one, so the new minimum can be at most one shorter. If an identical transfer appears under all four outcomes, paying it in full preserves the other suggestions in each outcome, assuming no other change. [Book-order replays](../findings/025-two-bank-installments/finding.md) · [Four-outcome grid](bank_outcomes.py) · [Full-payment argument](README.md#paying-a-suggestion-in-full)

The [three-bank comparison](three-bank-results.md) checks the six intermediate outcomes. The [two-extra bound](bank-payment-bound.md) explains how an unchanged $20 instruction can cost two transfers. [027](../findings/027-pastry-payments/finding.md) checks pairs of individually usable payments, and [031](../findings/031-amount-to-cy/finding.md) checks different amounts to a single recipient.

The completed tables exclude 22,399 groups in the 8-member run through $30, whose full grid was unfinished at this checkpoint.
