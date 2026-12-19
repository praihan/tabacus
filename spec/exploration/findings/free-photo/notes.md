# Rounding and settlement when a newcomer owes nothing

## 2026-12-17 · Research · Who gets the last two cents?

The two leftover cents move from Cal and Dee to Ada and Bea.
These fractional cents are rounded here for readability. None tie.

| Photos counted | Ada | Bea | Cal | Dee | Gus |
| --- | ---: | ---: | ---: | ---: | ---: |
| 40,000 | 0.48125 | 0.46875 | 0.55000 | 0.50000 | — |
| 40,001 | 0.47656 | 0.46094 | 0.43751 | 0.37502 | 0.24997 |

An independent agent considered a related example with counts
1,050, 1,950, 17,000 and 20,000. Its initial expectation was that
Gus would pay nothing and the instructions would stay put. After
considering the rounding and minimum count it predicted that all
recipients would change. That version, checked separately through
the public rules API, changes only two amounts. The [replays](cases.py)
use 750, 1,250, 18,000 and 20,000 to change all four.

**A shortcut the accepted checks miss.** We simulated rounding,
removing all participants charged zero and allocating once more
among the rest, keeping the zero rows. We skipped that second pass
on a free bill. All 40 accepted and 192 earlier research replays
passed, including the [one-cent split](../../../scenarios/expenses/test_rounding.py).
The 749 control still passed. The 750 example failed on shares at
step 15. The shortcut restored all four opening amounts and routes.

## 2026-12-17 · Research · How many people can a free share affect?

With a single bill and a newcomer allocated zero, every old amount
can change by at most 1¢. The newcomer’s exact share is below 1¢,
so each old exact share falls by less than that. Suppose h people
drop a whole cent when rounding down. There are h more leftover
cents to award. Each of those h people has a larger remainder than
before, so can be overtaken only by the other h − 1 and the newcomer.
Any previous winner among them keeps a cent. Nobody can lose two.

The penny changes sum to zero, so changing **all** amounts requires
an even number of original buyers. With two separate cardholders
and one payment per buyer, two buyers cannot both swap cards and
change their amounts. That would reverse the order of the amounts,
but a higher weight can never get a smaller share than a lower
weight on the same bill. Equal weights keep the same ID order.

### A construction for any even number from four up

Let there be 2k buyers, k ≥ 2. Take m = 4(k − 1), choose a large
integer Q and set L = (k − 1)Q + 3k. The cards cover L − 1 and L
cents. Use the following photo counts.

| Buyers | Photos each | Cents before | Cents after |
| --- | ---: | ---: | ---: |
| k small | 5m/2 | 2 | 3 |
| k − 1 medium | mQ + 2k | Q + 1 | Q |
| One large | mL | L | L − 1 |

There are 2mL photos. Before adding Gus the fractional cents for
the small, medium and large buyers are respectively 1/2 − 5/(4L),
1/2 + 5k/(4L(k − 1)) and 1/2. The k medium and large buyers win.
As Q grows, these fractions all approach 1/2.

Adding one photo reduces each exact amount by that amount divided
by 2mL + 1. As Q grows, those reductions approach zero for small
buyers, 1/(2m(k − 1)) for medium buyers and 1/(2m) for the large
buyer. Gus’s exact share approaches 1/m, at most 1/4. So for all
sufficiently large Q nobody crosses a whole cent and the k small
buyers win every leftover cent. Ties within a row never decide an
award. The same argument about the last penny on the larger card
forces everyone to switch. We checked the amounts and plans through
the public API with Q = 32k for 4, 6, 8 and 10 buyers.
