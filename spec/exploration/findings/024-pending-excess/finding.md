+++
status = "open"
areas = ["payments", "expenses", "settlement"]
+++

# A $40 excess can produce two $40 transfers that depend on a bank payment clearing

Bo schedules $100 for Cy’s purchase of his rail ticket. Before the money
arrives, Cy corrects its price to $60. Dev separately bought Ana a ticket.
The bank schedule is an external commitment. Tabacus records actual transfers.

**Member expectation.** With Ana’s ticket at $100, a fresh model expected
Ana to pay Dev, Bo to ask his bank about changing the transfer, and Cy to
return $40 only if she really received $100.

| Ana’s ticket | Confirmed ledger before the bank sends anything | If Bo’s $100 clears |
| --- | --- | --- |
| $100 | Ana pays Dev $100; Bo pays Cy $60 | Ana still pays Dev $100. Cy returns $40 to Bo. |
| $40 | Ana pays Dev $40; Bo pays Cy $60 | Ana pays **Bo** $40 and **Cy pays Dev** $40. No direct return between Cy and Bo appears. |

If Ana and Cy make those last two $40 payments early and the bank cancels,
Bo now owes Cy **$100**. Waiting for confirmation or following the confirmed
plan before any bank transfer avoids paying a current debtor or asking a
current creditor to send money in anticipation. [Five Casebook replays](cases.py)

**Boundary.** A promised transfer within both the sender’s remaining debt
and the recipient’s remaining credit still leaves everyone on their original
side of the ledger. Larger promises can switch either role. Check promises
to the same recipient together: two $60 payments individually fit a $100
claim but together leave $20 to forward. A fresh model given that outing
expected the shopper to wait for both actual receipts before forwarding it.
[Bounded comparison](../../experiments/pending_transfer.py)

**Review question.** If members could preview a scheduled payment, would it
help to mark which transfers depend on bank confirmation? The runner has no
pending-payment feature. These are comparisons of completed and canceled
paths, with an explicit assumption about what members do early.
[Payment rule](../../../tabacus-rules-of-engagement.md#payment)
