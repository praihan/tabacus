# Research notes for `gift-recipient-owes-for-ticket`

2026-12-13

## One gift across two classes

Maya promised $60 across Jo's $45 Saturday class and Leo's $55 Sunday
class, with Saturday first. Using Sunday's earlier receipt first makes
Jo pay $40. Keeping the promised order makes Leo pay $40. After Jo pays,
fixing the order redirects $40 from Leo to Jo. With the same pupil in both
classes, the receipt breakdown changes and the amount owed stays the same.
A fresh model expected Saturday to take priority.

Once Leo pays $40, changing Saturday's price alone leaves everyone settled
because Maya paid for and bears that entire receipt. Reapplying the $60 cap
has a different result. The first $15 of an increase uses up the gift
available for Sunday. Leo owes all of a $10 increase. At $20 extra, Jo owes
$5 and Leo $15, as a second independent prediction anticipated. The family
supplies both priority and updated shares. [Replays](cases.py)

## What Leo needs to check

2026-12-13

Jo takes Friday and Sunday classes. Leo takes Saturday. Maya pays the
center $120 and gives the first $60 in class order. On Monday, with
prices entered as $30, $60 and $30, both pupils send her $30. Tuesday's
itemized receipt changes only how Jo's $60 was divided. Each pupil's
total fees, both bank payments and the family gift stay fixed.

| Jo's Friday and Sunday fees | Gift left for Leo | Leo's cost after the gift | Settlement after Monday's payments |
| --- | ---: | ---: | --- |
| $30 and $30 | $30 | $30 | Already settled |
| $50 and $10 | $10 | $50 | Leo pays Jo $20 |
| $10 and $50 | $50 | $10 | Jo pays Leo $20 |

**Before replay**, a fresh model given the $50 Friday story expected Leo
to send Jo $20. It also allowed Maya to return $20 to Jo and collect $20
from Leo. It kept the gift, priority and both Monday transfers intact.

**What to check.** With a fixed gift applied in order, Leo needs the
amount used **before** his class. Subtract that from $60, cover as much
of his fee as the remainder allows, then count what he already paid.
Later fees cannot change his share. Here his cost equals Friday’s fee,
so only a Friday price above $30 leaves him owing more. He can check
the amount without a breakdown of Sunday. Who receives the transfer
still depends on the group balances.

This is the smallest example with fixed class order, one pupil per class
and unchanged total fees for each pupil. To move cost from before Leo to
after him, Jo needs one class on each side of his. With one class apiece
both prices would be fixed.

**Observed behavior.** After just the two price edits Leo still looks
settled. Saturday's saved split is unchanged. The family must reapply
the gift explicitly. For a $50 Friday, following the first suggestion
sends $20 from Maya to Jo. Fixing Saturday then sends $20 from Leo to
Maya. Checking the remaining gift first lets Leo pay Jo directly.
The three new [replays](cases.py) use one expense per class. The promise
and the itemized receipt come from the family.
