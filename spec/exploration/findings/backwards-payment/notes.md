# Payment identity and retries

## 2026-12-17 · Research · Swapping the parties

Requiring sender and recipient to match as well as ID in an isolated
duplicate check let all 40 accepted stories and `desk.once` pass.
`desk.try_again` failed at step 9 when the reversed retry succeeded.

The public API rejected all 324 retries with the original ID and accepted
all 324 with a fresh ID. We crossed six directed pairs among three members,
three recorders, the original date or day before, three recording times
(one minute earlier, equal or one minute later) and amounts of 1¢, $80 or
$160. All 18 real $80 repayments left $80 due with the reversed entry
present. Each settled the debt on its own.

## 2026-12-20 · Research · Two amounts under one payment ID

The first entry applies $30 to the $80 desk. In separate local
replays I checked for a duplicate using the ID plus the amount,
then the ID plus the payment date. Both mistakes passed all 40
accepted and 210 earlier research stories, including the reversed
payment. Step 8 of `desk.two_installments` caught each error.

Under either mistake the model could store both transfers under
one ID. The balance would reach zero but the ID would no longer
identify which transfer a member meant.

On the unmodified rules API I tried a second payment of $30 or $50
dated Saturday or Sunday, holding Maya and the recording instant
fixed. All four retries under the first ID failed. All four entries
under a fresh ID succeeded.

## 2026-12-20 · Research · A retry after another payment

I checked an incoming ID only against the last payment in the Circle.
All 40 accepted stories passed, including the immediate retry.
Step 23 of `desk.two_installments` caught the delayed retry.
A separate run through the rules API with the same simulated mistake
left Maya owing $30. The unchanged model rejects the retry and keeps
both members settled.
