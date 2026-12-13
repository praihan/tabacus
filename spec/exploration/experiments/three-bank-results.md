# What six intermediate bank outcomes cost

Completed grids as of 2026-12-13 18:11 UTC, based on `800c619`.

Three distinct senders schedule installments on suggested transfers. The table counts
instructions for another sender that appear both before any installment and after
all three. For each instruction, take its highest extra transfer count over the six
intermediate clearance outcomes. Zero includes instructions that could equally well
be used in a shortest alternative plan. A group may contribute several observations.

| Members | Largest balance | Sample | Groups | Schedules | Matching instructions | Zero extra | One extra | Two extra |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | $40 | All | 15,200 | 540 | 345 | 345 | 0 | 0 |
| 6 | $60 | All | 121,470 | 72,300 | 51,165 | 49,695 | 1,470 | 0 |
| 6 | $80 | All | 526,000 | 1,324,830 | 943,215 | 887,925 | 55,290 | 0 |
| 7 | $30 | All | 18,914 | 5,005 | 3,220 | 3,220 | 0 | 0 |
| 7 | $40 | All | 112,308 | 169,330 | 108,101 | 99,246 | 8,855 | 0 |
| 7 | $60 | All | 1,352,904 | 12,107,424 | 7,821,513 | 6,596,898 | 1,223,320 | 1,295 |
| 7 | $80 | Seeded | 1,500 | 38,058 | 25,429 | 20,941 | 4,459 | 29 |
| 8 | $20 | All | 5,796 | 1,400 | 560 | 560 | 0 | 0 |
| 8 | $30 | All | 107,338 | 167,440 | 83,104 | 82,936 | 168 | 0 |
| 8 | $80 | Seeded | 800 | 70,495 | 56,596 | 50,676 | 5,908 | 12 |
| 8 | $100 | Seeded | 2,000 | 366,627 | 304,711 | 267,452 | 37,240 | 19 |
| 9 | $80 | Seeded | 300 | 44,883 | 47,965 | 44,207 | 3,746 | 12 |

Exact rows cover all labeled, nonzero balances from $10 through the given maximum in
$10 increments, with at least two people on each side. Sample rows use the fixed
seed in the balance generator. Run `python -m exploration.experiments.three_banks 7 3`
from `spec/`, substituting the member count and maximum in $10 units. Add
`--sample N` for a seeded row of N groups. The grids describe the inputs tested.
[Team kit example and bound](bank-payment-bound.md) · [Search](three_banks.py)
