+++
kind = "surprise"
example = "club.waived"
control = "club.paid"
+++

# A dollar forgiven at lunch changes where all three teams send their money

Ana tells Bo and Cy to forget 50¢ each. A week later, six other club
members share $150 of tournament costs. Each team now gets entirely
different recipients. Bo and Cy each have a suggestion to pay a volunteer.

## Story

The club shares a Circle. Ana pays $31.50 for lunch with Bo and Cy.
They each send her $10. All three consider lunch settled.

Gus spends $59 on drinks, Hal $50.50 on snacks and Ivy $40.50 on badges.
Dev, Eli and Flo split the costs by team size, with four, five and six
players respectively. Nobody from lunch took part.

## Expectation

Before replay I expected the open dollar to connect the two outings.
Someone who agreed to [forgive a small balance](../../../design/settlement.md#late-expenses-and-corrections)
might expect to keep ignoring the same two payments.

## Rule

The [balance calculation](../../../design/balances.md#calculation)
still includes both 50¢ debts. Every [shortest plan](../../../design/settlement.md#plans)
now connects all three diners to the tournament. Settling the outings
separately would take [seven payments instead of six](notes.md).

## Comparison

The [replays](cases.py) change only how much Bo and Cy send for lunch.
These are the suggestions when all the tournament bills are in.

| Team | Each sent $10 | Each sent $10.50 |
| --- | --- | --- |
| Dev owes $40 | Ivy $40 | Gus $9 and Hal $31 |
| Eli owes $50 | Hal $50 | Gus $50 |
| Flo owes $60 | Ana $1 and Gus $59 | Hal $19.50 and Ivy $40.50 |

Skipping the three payments involving diners leaves the volunteers
$1 short. Flo can send Hal and Ivy 50¢ each instead. The six tournament
members then settle in five payments totaling $150, and the original
two lunch suggestions return.

## Limit

The waiver happens outside Tabacus. With only **one** forgiven payment,
keeping the outings separate always ties for the shortest plan or wins
outright. Even so, in `climbing.ana_pays` paying the last penny changes
every buyer’s recipients on a $44 order. In `climbing.cy_pays` a buyer
pays a volunteer that penny instead and all three larger transfers stay.

Two waivers to one friend can force the outings together, as at the
tournament. In a [twelve-member example](notes.md), three waivers
totaling $1.50 change every buyer’s recipients under **any** tie-break.
