+++
kind = "surprise"
example = "shirts.check_each"
control = "shirts.cent_less"
+++

# Bo sends $1 to confirm Flo’s account. The other $99 goes to Eli.

Bo tests Eli’s account too. Now his only suggestion is to pay Dev
$98. After each of the first two tests, every shortest way to finish
leaves Bo paying someone other than the friend he just checked.

## Story

Ana, Bo and Cy order 13, 10 and 16 team shirts at $10 each. Dev, Eli
and Flo cover $98, $131 and $161. Bo wants to confirm that each new
recipient can receive money before sending a larger amount.

Ana and Cy wait. Bo records each transfer immediately and checks
again after each test. Nobody edits the bill.

## Rule

Each [test transfer](../../../design/payments.md#recording) counts
toward the order. The [minimum number of payments left](../../../design/settlement.md#plans)
drops from five to four after the first dollar and to three after
the second.

| What Bo has sent | His only suggestion | Who pays the friend Bo just tested |
| --- | --- | --- |
| Nothing | Flo $100 | — |
| Flo $1 | Eli $99 | Cy pays Flo $160 |
| Flo and Eli $1 each | Dev $98 | Ana pays Eli $130 |
| Flo, Eli and Dev $1 each | Dev $97 | Bo still pays Dev |

## Comparison

All [three replays](cases.py) settle $390 in six transfers.

| What Bo does | Bo’s transfers | Ana’s and Cy’s transfers combined |
| --- | ---: | ---: |
| Tests each suggested recipient, then sends Dev $97 | 4 | 2 |
| Tests Flo with 99¢, then follows the list and sends her $99.01 | 2 | 4 |
| Tests Flo with $1, then sends her $99 despite the change | 2 | 4 |

The last two routes restore Ana’s and Cy’s original instructions.

## Limit

The friends’ confirmations happen outside Tabacus. [Member order](../../../design/settlement.md#ties)
matters to the initial list and to Bo getting Eli next. Once each
of the first two dollars is on record, [changing the tie-break](notes.md)
cannot keep the recipient Bo just tested.
