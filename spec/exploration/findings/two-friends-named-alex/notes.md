## 2026-12-20 · Research · The two friends receive payments

In separate local replays I looked up either the recipient or the
recorder by taking the lowest ID with that name. Both mistakes passed
the 40 accepted and 210 earlier research stories. In
`tickets.two_recipients`, step 5 caught the wrong recipient and step
8 caught the wrong recorder. Each error was visible after a single
reimbursement, before the second Alex received anything.

In a separate check through the rules API I kept the first recipient
at ID 3 and changed only the recorder to ID 2. The $90 still due went
to ID 2 in both cases. The history distinguished who recorded it.

## 2026-12-20 · Research · The second cardholder changes

I replayed the stories with a correction skipped if the payer
names and amounts matched. All 40 accepted stories and the 210
research stories from the start of this run passed. Step 15 of
`tickets.cardholder_correction` caught the $90 credited to the wrong
Alex. Counting the new pair of card slips as additions to the old
list instead raised the recorded contributions to $270 and blocked
the $180 correction at step 11.

In a separate rules API check Lee paid ID 3 before the correction.
That left everyone settled after the correction.
