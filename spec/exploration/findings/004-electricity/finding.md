+++
status = "open"
priority = "routine"
areas = ["splits", "payments", "settlement"]
+++

# Leo paid Maya for September. Why does Jo pay him back?

Maya covered the household’s $120 September electricity bill. Jo and Leo
each sent her $40, settling the bill. Maya then covered October’s $90 bill.
In November the housemates corrected their September agreement. Only Maya
and Jo shared September. All three still shared October equally.

**Member expectation.** Before the original replay, a fresh model predicted
Jo would send Maya $50, covering her remaining $20 for September and $30 for
October. It expected Maya to return $10 to Leo after counting his October
share, or to return $40 and have Leo pay his $30 separately. It expected
both September payments and the October agreement to stand.

**Design.** The September edit changes each participant’s share to $60.
October has its own dated definition. Both $40 payments still count in
the same Circle, where settlement uses each member’s balance across bills.
[Dates and corrections](../../../tabacus-rules-of-engagement.md#dates-and-corrections)

**Observed behavior.** Leo’s $40 payment covers his $30 October share and
leaves him $10 to collect. Jo owes $50. Tabacus suggests she pay Maya $40
and Leo $10. Following those suggestions settles everyone. If Jo sends
Maya the full $50 instead, Maya can send Leo $10 and everyone also settles
in two transfers. With a $120 October bill, Leo’s $40 share uses his credit
exactly and Jo owes only Maya $60. [Three replay cases](cases.py)

**Recommendation.** Keep this example in routine review. It checks that a
September correction preserves a real payment and October’s agreement, and
shows why someone other than the original recipient can repay Leo.
