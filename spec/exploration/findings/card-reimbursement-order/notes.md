# Research notes for `card-reimbursement-order`

2026-12-13

## Why the available cash matters

After Bo is paid, Ana, Cy and Dev have $10 among them and must move
$30, $20 and $20 along the three remaining receipts. No transfer can
exceed $10. Seven further payments suffice by circulating the $10 twice
and then paying Cy the last $10. With zero available, nobody can start.

More generally, if the three amounts are r + c, r and r with c available,
each transfer is at most c. Circulating c at a time, then any remainder,
attains the lower bound of 3 × ceil(r / c) + 1 transfers for positive c.
The historical comparison checked 600 combinations including zero cash.

With installments, every person needs enough cash plus future receipts
to cover their payments. Every connected set of unpaid receipts also
needs at least a cent to start. To see why this suffices, draw an arrow
for each cent owed. Add a temporary vertex supplying each person's opening
cash and collecting their ending cash. Incoming and outgoing counts now
match everywhere. Each funded component can be walked in a closed tour
using every arrow once, so each real cent has a funded route.

All 73,152 reachable states tested agreed with this criterion. The search
used three people with 0–2 units or four people with 0–1 per directed debt,
starting with net debts and optionally one extra unit. These are outside
cash constraints with immediate reuse, no fees and receipt matching.
[Casebook](cases.py) checks actual transfers and net settlement.
