+++
kind = "coverage"
example = "hire.flo"
control = "hire.gus"
+++

# Comparing only the first payment can leave Gus forwarding $20

A shortcut gets the entire opening list right. As soon as Dev pays
exactly as suggested, it redirects Cy’s $20 to Gus. Ana has already
sent Gus all $30 he can keep. All 40 accepted stories miss the error.

## Story

Four teams hire 17 paddles at $10 each. Ana takes five, Bo two,
Cy five and Dev five. Eli, Flo, Gus and Hal put $30, $80, $30 and
$30 on their cards.

Ana sends Gus $30. Before she records it, Dev sends Flo $50 and
records his payment. Cy checks where to send his first $20.

## Rule

Tabacus [compares complete lists](../../../design/settlement.md#ties)
when several plans tie for the fewest payments. After Dev pays,
these two six-payment lists start with Ana sending Eli $10.
**Ana’s second payment decides the tie.** Sending Flo $10 wins
over sending her $30.

| Buyer | Current suggestions | Simulated shortcut |
| --- | --- | --- |
| Ana | Eli $10, Flo $10, Gus $30 | Eli $10, Flo $30, Gus $10 |
| Bo | Eli $20 | Eli $20 |
| Cy | Flo $20, Hal $30 | Gus $20, Hal $30 |

## Comparison

In both [replays](cases.py) the model preserves the six unpaid
instructions. Only Cy’s choice changes.

* Cy pays Flo as suggested. Seven transfers move $170.
* Cy pays Gus as the [shortcut](notes.md) would suggest. When Ana
  records her transfer, Gus owes $20. He sends it to Flo, bringing
  the total to $190 in eight transfers.

The [accepted tie](../../../scenarios/settlement/test_plans.py)
between two amounts differs on the first payment. The
[accepted payment order](../../../scenarios/settlement/test_payment_order.py)
leaves only one instruction to check.

## Limit

The shortcut is a simulated implementation mistake. The extra
transfer requires Cy to act before Ana records her payment.
The wrong list alone would still settle everyone in six more
payments if Ana had yet to send anything.
