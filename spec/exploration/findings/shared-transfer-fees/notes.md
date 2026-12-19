# When sharing the next fee prevents settlement

## 2026-12-17 · Research · Two roommates

After Jo repays $100 in full and records an even fee of 2*k* cents,
Maya owes *k*. If the debtor owes between 1 and *k* and sends up to
that amount, the remaining debt is between 0 and *k* − 1. Covering
the other's share gives the sender 1 through *k* in credit. Repeat
in reverse. They cannot settle.

With a $1 fee, overpaying by 1¢ gives Jo a 51¢ debt. She sends
1¢ and covers 50¢ for Maya. One follow-up cannot suffice since
any payment by Maya gives her credit and one by Jo increases
Maya's debt.

For an odd fee of twice *k* plus one cents, the earlier ID bears
*k* + 1 and the later ID bears *k*. If Maya has the earlier ID she
owes *k* + 1. Sending a penny and covering *k* for Jo settles them.
If Maya has the later ID she owes *k*. For positive *k*, she can
pay it in full and Jo can then use the penny payment. If *k* is zero
they are already settled.

For each fee from 1¢ through $2 and both ID orders, the public API
checked every cent up to the debt, adding each fee immediately. Visit
each balance once in order of increasing payments until settlement or
exhaustion. Across 1,030,100 transitions, none of the 200 even-fee
starts settled. Of the odd fees one started settled, 100 took one
more payment and 99 took two.

## 2026-12-17 · Research · The last payment in a club

After Jo repays Maya in full, members share each fee and pay only
toward current suggestions. Just before settlement the sender must be
the only debtor. All others need credit for their shares of the last
fee. The recipient needs enough extra credit for the transfer. The
final transfer therefore covers only part of that suggestion.

### Three people

With 40¢ shares a sender can end up at most 80¢ in credit, losing
at least 40¢ with each later fee. Only the last two senders can
have credit. The final recipient needs more than 40¢, so must have
sent last. The other creditor needs exactly 40¢, so must have sent
just before that and received nothing since.

The most recent transfer therefore went to the eventual final sender.
They had enough credit to receive it, so the fee left them owing at
most 40¢. They would need to owe more than 80¢ to finish. This
excludes every finish under those conditions. [`fees.three`](cases.py)
shows one loop.

### Four people

Each owes 30¢ per fee. After the last $100 of supplies is paid,
Maya sends Jo 10¢, Bo sends Maya 60¢, Maya sends Jo another 10¢
and Jo sends Maya 20¢. Leo owes $1.50. He pays Jo 60¢ of a 90¢
suggestion. By covering the other three members' shares of his fee
he clears the remaining 90¢.

Why at least five further payments? Before the final payment the
three creditors must be the previous three senders. A sender starts
with at most 90¢ of credit and loses at least 30¢ per subsequent fee.
The oldest of the three must have reached 90¢ and received no money
since. One or two further payments cannot give three people credit.

* If the club finished on its third further payment, that oldest
  sender would be Jo. The first follow-up had to go to Jo, the
  only person due money.
* If it finished on the fourth, the oldest sender would be the
  first to reimburse Jo. They had to send their full 30¢. Jo would
  have just 30¢ of credit left. The next person could only pay Jo,
  since the oldest sender cannot receive anything. That next sender
  began owing 60¢ and could pay at most 30¢, leaving them at most
  60¢ of credit after the fee. Now Jo has no credit. The third
  transfer must go to that second sender. Taking it and paying
  their 30¢ fee share would leave them less than the 30¢ they need.

## 2026-12-17 · Research · Three people and a penny either way

[Club replays](cases.py) use Maya, Jo and Leo in ID order. Jo pays first.

| Service fee | Their shares in cents | Further transfers in cents | Total fees |
| --- | --- | --- | ---: |
| $1.19 | 40, 40, 39 | Maya → Jo 39, Leo → Maya 78, Maya → Leo 1, Jo → Leo 1 | $5.95 |
| $1.20 | 40, 40, 40 | No finish | — |
| $1.21 | 41, 40, 40 | Leo → Jo 1, Maya → Leo 2 | $3.63 |

### When a finish exists

For a fee of at least 3¢, exactly the multiples of three prevent
a finish. The proof for 40¢ shares above works for any equal positive
shares. With one or two cents left over, the following routes work
for every initial sender. All amounts here are cents, and *k* ≥ 1.
With three people there is only one debtor or only one creditor, so
each debtor can pay any creditor up to the smaller balance.

| Fee | A’s share | B and C each | Initial sender | Further transfers |
| --- | ---: | ---: | --- | --- |
| 3*k* + 1 | *k* + 1 | *k* | B | C → B 1, A → C 2 |
| 3*k* + 1 | *k* + 1 | *k* | A | B → A *k*, A → B 1, C → A *k* − 1 |
| 3*k* + 2 | *k* | *k* + 1 | A | B → A 1, C → A 1 |
| 3*k* + 2 | *k* | *k* + 1 | B | C → B *k*, A → C 2*k*, then the row above |

Exchange B and C for an initial payment by C. In the second row
only, when *k* = 1 use B → A 1, C → B 1, A → C 1 instead. In
the last row the first two payments leave the club settled just
before A’s fee is recorded, giving the previous row’s starting
point. We checked every listed payment against the public rules
API for all *k* from 1 through 100 and all three initial senders.
All 600 routes settled after 1,700 follow-up transfers in total.

### Why four are necessary in the last row

A single further payment cannot settle any row. Someone other
than the two parties would go deeper into debt. The last sender
must be the only debtor just before sending. Both others need
at least their own fee shares in credit.

Suppose B originally paid the service fee of 3*k* + 2. After the
first follow-up, B’s balance is *k* less whatever B received.
The third person is still in debt, so the next payment cannot
finish. If that third person pays next, B ends up owing at most
*k* + 2. That is too little for B to settle in one transfer since
B must cover 2*k* + 1 for the others plus a positive payment.

The only other possible second sender is B. This requires C to
have sent *k* + 1, leaving B owing exactly a penny. B can only
return it to C, who then has *k* − 1 in credit. C needs at least
*k* + 1 before the final payment. Either way three are insufficient.
