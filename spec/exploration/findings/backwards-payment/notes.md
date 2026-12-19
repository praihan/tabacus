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
