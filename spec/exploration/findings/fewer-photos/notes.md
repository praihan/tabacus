# How two price calculations can reverse the direction of a payment

## 2026-12-17 · Research · Following the last cents

The table shows the remainders in ten-thousandths of a cent for the
25-photo [correction](cases.py). Bold values win the leftover cents.

| Bill | When | Ada | Bea | Cal | Dev |
| --- | --- | ---: | ---: | ---: | ---: |
| Storage | Before | **4500** | 500 | 3500 | 1500 |
| Storage | After | 6249 | **8751** | **7225** | **7775** |
| Backup | Before | **9500** | 5500 | **8500** | **6500** |
| Backup | After | 1299 | **3701** | 3475 | 1525 |

Ada’s storage cost rises from 87.45¢ to 87.6249¢ but loses the extra
cent. Bea’s backup cost falls from 809.55¢ to 809.3701¢ but wins one.

## 2026-12-17 · Research · Why four people and two bills are necessary

Hold prices, membership, contributions and transfers fixed. On a single
bill a rising exact share can cost less only by losing a leftover cent
without crossing a whole cent. A falling share can cost more only by
the reverse. Both changes together would require the rising remainder
to lose rank to the falling one. This requires separate bills.

If only one proportion rises and its whole-cent part stays fixed, each
person overtaking it must have lost a whole cent. Each such loss creates
at least one more cent to award, so the rising share keeps its place.
Reverse the correction to see why a sole falling proportion cannot cost
more. At least two proportions must rise and two fall. The example
attains both bounds.
