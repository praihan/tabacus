+++
status = "open"
areas = ["expenses", "splits", "payments"]
+++

# The same $20 goes back to a different sponsor when Leo checks the room split

Maya promises the first $60 of the room hire for a family party. Jo offers
up to $60 for the rest of the room and then pizza. Leo covers any shortfall.
On Friday Leo enters the $120 quote as equal shares for Maya and Jo. Each
sends him $60. On Saturday he pays the venue **$80** and buys **$40** of pizza.

**Member expectation.** Before replay, a fresh model expected no further
payments. It would keep both Friday transfers and dates, correct the room
and add the pizza. It assigned $60 of the room to Maya and $20 to Jo,
leaving Jo’s other $40 for pizza.

**What Leo sees.** Correcting the price keeps the equal proportions.
The room now costs each sponsor $40, leaving two $20 credits. If Leo puts
Jo’s apparent $20 toward pizza and covers the other $20 himself, the app
asks him to return $20 to Maya. If he does, fixing both splits makes
**Maya send the $20 straight back**. Checking the room priority first
leaves Jo with the full $40 credit and everyone settled after pizza.

**A smaller order isolates the problem.** With a $20 pizza entirely on
Jo in both versions, only the room shares change.

| Maya’s and Jo’s room shares | Who gets the unused $20? |
| --- | --- |
| $40 and $40 | Leo pays Maya. |
| $60 and $20 | Leo pays Jo. If Leo already paid Maya, Maya must forward $20 to Jo. |

**For review.** Would showing both shares before and after a price edit
help Leo check who can use the savings before returning money? Equal
weights correctly rescale. The family supplies the priority and the
restriction on pizza. A 3:1 split works at $80 and needs checking again
at another price. The quote was entered early. There was no merchant refund.
[Expense rules](../../../tabacus-rules-of-engagement.md#expense) · [Four replays of observed behavior](cases.py)
