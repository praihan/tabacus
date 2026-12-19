# Spending incoming payments across two Circles

## 2026-12-17 · Research · Why the first amount matters

In both [Circles](cases.py) Ada and Bo have IDs 1 and 2. Band gives
Dee and Cal 3 and 4, Robotics reverses them. Only Ada has cash. Each
transfer can cover part or all of a current suggestion. The friends
cannot borrow or net balances across clubs.

Until Bo or Dee receives money, only Ada and Cal can pay. Each payment
reduces matching balances. The other pair stays at $49.99. In Robotics
Cal pays Ada even at a tie because both come first by ID. In Band
Ada switches to Dee only at $49.99. Starting above 1¢ skips that tie
permanently.

The public API confirmed this over all 5,001 cumulative amounts from
zero to $50 in cents per club. Four transfers would force the opening
pairs and neither Bo nor Dee could start. Five is therefore minimal
even with free choice of recipient.

## 2026-12-17 · Research · Cash needed today

| Ada starts with | Fewest payments for both clubs |
| --- | ---: |
| $50 | 5 |
| $49.99 | 6 |
| $49.98 | 9 |
| $10 | 21 |
| $1 | 201 |
| 1¢ | 19,998 |

After Ada’s first penny, the pairings never change again under
these conditions. A partial payment keeps the two balances of its
pair equal in magnitude. Whenever the pairs tie, the IDs select
the same routes. Three routes each need 4,999 cents and Cal must
send Ada 5,000 cents. No transfer can exceed the initial cash s in
cents. Counting the first penny, the lower bound is

`1 + 3 × ceil(4999 / s) + ceil(5000 / s)`.

To reach it, circulate money from Ada to Dee to Bo to Cal to Ada.
Use the following amounts, stopping each route once paid in full.

- If s = 1 or dividing 5,000 by s leaves remainder 1, Cal first
  gives the opening penny back to Ada. Send s around the four
  friends repeatedly, with a smaller last round if needed.
- Otherwise circulate s − 1 along the first three routes. Cal
  adds the opening penny and returns s to Ada. All routes now
  need 5,000 − s cents. Circulate s until the last round, when
  everyone sends the remaining amount.

The public API tested this construction from 1¢ through $50 in cents.
Before all 198,418 transfers we checked cash and current instructions.
All 5,000 starts met the bound, settled both Circles with $99.99 each
and restored Ada’s cash. Cash was tracked externally without fees,
delays or any minimum above a penny.
