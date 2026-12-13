+++
status = "open"
areas = ["payments", "settlement"]
+++

# Either pastry buyer can pay Dev, but if both do Ana must pay twice

Ana orders a $40 cake. Bo and Cy each order a $10 pastry box. Dev and Eli
each pay the bakery $30. Bo and Cy both write down the original suggestion
to pay Dev $10. Ana then sends Eli a $20 installment. Three debtors now
owe $20, $10 and $10. Dev is due $30 and Eli $10.

| Who follows their original $10 instruction? | How the rest settles | Transfers after Ana’s installment |
| --- | --- | ---: |
| Bo pays Dev | Ana pays Dev $20 and Cy pays Eli $10 | 3 |
| Cy pays Dev | Ana pays Dev $20 and Bo pays Eli $10 | 3 |
| Both pay Dev | Ana pays Dev $10 and Eli $10 | 4 |

**Member expectation.** A fresh model expected both pastry buyers to pay
Dev and Ana to split her remaining $20. It got every balance and payment
right for that choice, and would check whether Eli received the installment
before asking Ana to repeat it.

**Observed behavior.** Each written instruction individually belongs to a
shortest plan. Only one can be used if the group wants to finish in three
payments. The live list picks Bo for Dev. If Cy pays Dev first, the refresh
picks Eli for Bo. All routes reimburse both shoppers in full. Without the
installment, the original list works for everyone.
[Settlement rule](../../../tabacus-rules-of-engagement.md#balances-and-settlement-suggestions) · [Casebook replays](cases.py)

**For review.** If an interface ever identifies previous suggestions that
members can still use, check the proposed payments together. In the five-
person grid through $60, 230 of 25,420 pairs that individually preserved
the minimum cost an extra transfer when combined. In larger groups this
can happen even when the two payments have different recipients.
[Joint payment comparison](../../experiments/joint_bank_choice.py)

With a third pastry buyer, any two can follow their notes. All three
doing so leaves Ana paying twice. Even checking every pair misses it.
[Three-box replay and larger orders](../../experiments/bakery-orders.md)
