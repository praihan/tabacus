# When can the first transfer cover the fee too?

## 2026-12-20 · Research · A percentage instead of a flat fee

Assume the recipient gets the whole transfer. The service charges
the sender 1% separately, rounded to the nearest cent with half cents
rounded up. There is no minimum. The friends split every nonzero fee
equally, using the usual [rounding rule](../../../design/splits.md#rounding).

Jo owes $101 before paying. Each dollar she sends reduces her debt
by a dollar. When Jo pays the service, Maya’s share of that fee also
reduces Jo’s debt.

| Jo sends | Fee | Maya’s share if Maya has the lower ID | Jo’s debt reduced by |
| --- | ---: | ---: | ---: |
| $100.49 | $1.00 | $0.50 | $100.99 |
| $100.50 | $1.01 | $0.51 | $101.01 |

Maya’s share cannot fall as the fee increases. Those consecutive
cent amounts skip $101. With Jo first, Maya’s share of $1.01 is 50¢
and the second row hits $101 exactly.

Maya has ID 2. For Jo at ID 1 and again at ID 3, the public API
checked every amount from 1¢ through $101 in 1¢ steps. Of 10,100
amounts per order, only $100.50 with Jo at ID 1 settled in one
transfer. Sending more than $101 would already give Jo a credit.

### Starting with the actual $101 suggestion

The [full-payment stories](cases.py) enter both fees as expenses.
The $101 transfer carries a $1.01 fee. The next payment costs 1¢
because either half a cent or 0.51¢ rounds up. A penny transfer costs
nothing under the assumed tariff.

| Story | Maya returns | Who takes the 1¢ fee | Jo then sends |
| --- | ---: | --- | ---: |
| `fee.full_maya_first` | 51¢ | Maya | Nothing |
| `fee.full_jo_first` | 50¢ | Jo | 1¢ |

Both routes move $101.51 between members and cost $1.02 in fees.
The first takes two payments and the second three.
