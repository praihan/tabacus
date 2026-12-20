# How far can the extra money travel?

## 2026-12-20 · Research · Two transfers awaiting entry

For the [concert](cases.py), everyone uses the current suggestion
at the time of sending. Only Ana sends before the correction. Her
$100 transfer is still her full debt afterward. Nobody sends again
while their own payment awaits entry.

| Time | Money moves | Ledger entry |
| --- | --- | --- |
| 10:01 | Ana to Flo | |
| 10:02 | | Eli corrects Bo’s ticket |
| 10:03 | Bo to Flo | Bo to Flo |
| 10:04 | Cy to Gus | |
| 10:05 | | Ana to Flo |
| 10:06 | Flo to Gus | Flo to Gus |
| 10:07 | Dev to Hal | |
| 10:08 | | Cy to Gus |
| 10:09 | Gus to Hal | Gus to Hal |
| 10:10 | | Dev to Hal |
| 10:11 | Hal to Eli | Hal to Eli |

In `tickets.wait` the buyers send and record at the very same times.
Flo waits until 10:11 and pays Eli. No one used a screenshot in
either case. The friends do not compare bank receipts before sending.

### Why seven is the limit here

After the correction each open credit is $100. All listed payments
are $100. No new credit can appear. A sender waits to record before
sending again, and receiving money while waiting can only increase
the amount they owe. Once someone’s credit reaches zero they cannot
appear as a recipient again.

At the instant a cardholder’s first $100 goes on record, at most one
other payment to them can already be on its way or awaiting entry.
Count even a transfer recorded immediately as outstanding until it
is entered. The last credit to close cannot have another payment
waiting. Everybody is then settled, and anyone still waiting to
record a transfer would still have a debt on the ledger.

That allows at most four payments to close the credits and three
more. The bound uses equal credits, full $100 payments, at most two
outstanding transfers, and no further changes.

## 2026-12-20 · Research · A transfer that no tie-break can redirect

At the fair, Eli, Flo and Gus cover $100, $10 and $80 for 19 boxes.
Ana, Bo and Dev take 7, 1 and 11 boxes. Flo also covers Cy’s tent.
Dev sends Flo $110 before she corrects the tent from $100 to $100.01.
Cy sends her $100.01 afterward. Ana sends Eli $70 on the latest list.

After Cy and Dev record, but before Ana does, the ledger has three
debtors. Ana owes $70, Bo $10 and Flo $100. Eli can collect $100 and
Gus $80. Three payments suffice. Each debtor must then pay just one
person, and only Eli can take Flo’s $100.

The earlier lists can depend on member order. The guarantee starts
at this particular set of balances. Waiting for Ana’s entry leaves
Eli just $30 to collect. Bo pays him $10 and Flo pays him $20.
Flo’s other $80 goes to Gus.

## 2026-12-20 · Research · More than twice the cost of the tickets

For a separate check, label fourteen members A through N in ID order.
A, B, C, D, F and H cover $100 each for E, G, I, J, L and N. K covers
M’s ticket, entered at $100.01. N pays H $100 as suggested. K corrects
M’s ticket to $100 before N records the transfer.

With up to three outstanding payments, the following sequence moves
$1,500. Each pair gives the sender first. In each row, send the listed
$100 transfers before recording the one in the last column. A dash
means nobody sends anything new.

| Send | Record |
| --- | --- |
| MH | NH |
| IC, LF | MH |
| JF | LF |
| HC | JF |
| GC | HC |
| FB | GC |
| EB | IC |
| CB | CB |
| CA | EB |
| — | FB |
| BA | BA |
| BD | CA |
| AD | BD |
| — | AD |
| DK | DK |

The public API and a separate Casebook replay checked every suggestion
at the time of sending, all 15 payments and final settlement. All seven
buyers send exactly $100 each. B and C each receive $300 and pass on
$200. This sequence requires unusually close coordination of delays.

I searched for a counterexample above $1,400 with seven buyers and
seven cards, stopping at the first. I varied the member order and the
buyer who had already paid the adjacent card in the earlier list.
I shuffled the 41,184 possibilities with Python’s Random, seed
2026122163. The first 1,305 were eligible and included the example.
For each I compared schedules by balances and outstanding transfers,
allowing one outstanding payment per sender. With only $100 credits,
the earliest debtor gets the first credits in ID order. I tried new
sends when a transfer was about to disappear from that list. The
larger replay stays outside the routine checks. This is one reachable
outcome, with no claim about frequency or a maximum.

## 2026-12-20 · Research · A cash limit for unequal credits

At the festival, Bo has $200 to collect and Ana, Dev and Gus have
$100 each. Once Dev corrects Eli’s ticket, the four credits total
$500. Flo’s pending $200 to Bo fits both balances at that point.
Cy then sends Bo another $200. The [replay](cases.py) checks the
list at the time the friends say they sent each payment.

| Recipient | Due after the correction | Received | Forwarded |
| --- | ---: | ---: | ---: |
| Bo | $200 | $400 | $200 |
| Ana | $100 | $200 | $100 |
| Dev | $100 | $200 | $100 |
| Gus | $100 | $100 | $0 |

With at most two payments awaiting entry, the total moved cannot
exceed twice the opening credits less the smallest credit. Here
that gives $1,000 − $100 = **$900**. The concert reaches the same
bound with equal credits at $800 − $100 = $700.

### Assumptions

Start just after the last correction, including one transfer already
sent but still absent from the ledger. Count it in the total moved.
Its amount must fit the sender’s debt and the recipient’s credit at
this point. After that, everyone sends a current suggestion, waits
to record their own transfer before sending again and makes no
further changes apart from payments. Even an immediately recorded
transfer counts as outstanding until entered.

### Why the limit holds

Nobody can send more than they owe. Between sending and recording,
payments they receive can only add to their debt. No new credit
can appear. Once a credit is gone, no new transfer can start toward
that person.

Consider someone initially due $100. When the last transfer to
them starts, all recorded payments to them plus that transfer
cover at most $100. At most one more transfer to them can still be
outstanding. It too is at most $100. The same reasoning limits
each recipient to twice their initial credit.

The last person with a credit receives exactly the amount due.
When their credit closes, all balances are zero. No transfer can
still be waiting because its sender would still have a debt.
This saves at least the smallest credit from the doubled total.

This bounds the money moved. The seven-payment limit at the
concert also relied on the $100 amounts. The fourteen-person example
above allows three outstanding transfers and exceeds twice the cost.

## 2026-12-20 · Research · Paying twice before recording

The two-transfer limit on outstanding payments alone cannot put a
ceiling on the total moved. It also matters whether a sender waits
for their own transfer to appear before paying again.

### Two tickets

Flo covers Ana’s seat and Eli covers Bo’s. Bo sends Eli $100.
Before Bo logs it, Flo corrects Ana’s ticket from $100.01 to $100.
Ana pays Eli $100 and records it. The ledger shows Bo owing Flo $100.
His transfer to Eli still awaits entry.

* In `matinee.wait_for_bo`, Bo logs his transfer. Eli sends Flo
  $100 and everyone is settled. Three payments move $300.
* In `matinee.pays_twice`, Bo sends Flo $100 too. He logs the
  payment to Eli first. Eli now sees a suggestion to pay Flo and
  sends $100. Once both payments to Flo are on record, she returns
  $100 to Bo. Five payments move $500.

### How the same situation comes back

In `matinee.back_to_bo`, the friends send each new payment before
logging the one in the middle column. Every transfer is $100.

| Time of new transfer | Still awaiting entry | Only current suggestion, followed in full |
| --- | --- | --- |
| 10:04 | Bo to Eli | Bo to Flo |
| 10:06 | Bo to Flo | Eli to Flo |
| 10:08 | Eli to Flo | Eli to Bo |
| 10:10 | Eli to Bo | Flo to Bo |
| 10:12 | Flo to Bo | Flo to Eli |
| 10:14 | Flo to Eli | Bo to Eli |

The six newly recorded payments leave Bo, Eli and Flo each having
sent and received $200 more. At 10:15 the balances are back where
they started. Bo still sees a suggestion to pay Flo, and a new $100
transfer from Bo to Eli awaits entry. Only the history and payment
IDs need to differ for these six steps to repeat. No further edits
or ties are needed.

This time the group stops to record Bo’s latest payment. Eli pays
Flo once more. All nine payments totaling $900 count. Even when
two payments were outstanding, their recipients or senders differed.

### How often someone must pay twice

In the first two rows Bo pays a second friend before recording.
Two entries later Eli faces exactly that choice, with Flo and Bo
as recipients. Each such pair of rows adds two transfers and passes
the choice to the next friend. Stopping after *k* pairs takes
3 + 2*k* payments altogether.

I checked the schedule through the public rules API at every stopping
point from zero through 36 pairs with ticket prices of 1¢, 99¢,
$1, $100 and $100.01. The starting correction was always a one-cent
reduction to the common price. Across all 185 trials I compared
each send with the current list, tracked unrecorded transfers and checked
every transfer against its final entry.

This requires someone to act on a second suggestion despite already
sending their entire debt. Repeating that choice across three people
would be unusual. The ledger has no information about an unrecorded
transfer.

### What if someone sends two payments they really owe?

The earlier cash limit still holds with two transfers awaiting entry
if, for each sender, **the combined amount they have sent and not yet
recorded fits their debt**. The other assumptions stay the same.

Recording one transfer reduces the amount still awaiting entry and
the sender’s debt equally. Incoming payments can only increase that
debt. So no outgoing payment can create a new credit. The argument
limiting receipts to twice the original credit still applies.

In `fair.wait` Flo owes $100. She could send the suggested $20 to
Eli and $80 to Gus before recording either and still meet this
condition. In `matinee.pays_twice` Bo has $200 awaiting entry
against $100 owed. The second transfer creates a fresh $100 credit
for Bo.
