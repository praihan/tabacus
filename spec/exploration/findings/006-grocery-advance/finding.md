+++
status = "open"
areas = ["expenses", "payments", "settlement"]
+++

# Returning Leo’s $10 grocery advance makes him pay again

Three housemates share groceries equally. Saturday’s entry says Maya paid
$60 and Jo $30. Leo sends Maya $40 and asks them to count the extra $10
toward his next share. On Sunday, Jo’s card slip brings the same bill to
$120. Maya and Jo each paid $60. Leo’s corrected share is exactly $40.

**Member expectation.** Before replay, a fresh model given only this story
expected Maya to pay Jo $20 and Leo to owe nothing. It would keep Leo’s
original $40 payment. The model was asked about the case where the
housemates kept the advance.

**Design.** A group credit is immediately collectible. Suggestions settle
the current ledger. Members can agree to carry the credit, but the payment
entry records only the amount applied. [Payment rule](../../../tabacus-rules-of-engagement.md#payment)

| After Leo sends $40 | Saturday | Sunday after the correction |
| --- | --- | --- |
| Carry the advance | Nobody sends more | Maya pays Jo $20 |
| Follow each suggestion | Maya returns $10 to Leo | Maya and Leo each pay Jo $10 |

Both paths settle everyone. Following Saturday’s suggestion adds **two
transfers** across the weekend. If Jo actually paid $45, the corrected bill
is $105 and keeping the advance leaves Leo $5 to collect. All three cases
check observed behavior. The intention to carry the credit comes from the
story. [Replays](cases.py)

**Review question.** Would it help to tell members that leaving a credit
outstanding applies it to future costs? In this household that would
explain when to skip a valid suggestion. Returning a credit immediately
still makes sense when the member wants the cash back.
