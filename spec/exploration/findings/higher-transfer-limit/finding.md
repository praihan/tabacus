+++
kind = "surprise"
example = "festival.hundred"
control = "festival.seventy_five"
+++

# Raising the transfer limit from $75 to $100 gives Ana an extra payment

Ana owes $75 either way. When Bo sends the maximum to Dev first,
following the latest suggestions takes four payments at the lower
limit and five at the higher one. Ana makes the extra transfer.

## Story

Ana buys one $75 pass and Bo buys three. Cy and Dev put $150 each on
their cards. Tabacus suggests Ana and Bo each send Cy $75 and Bo send
Dev $150. The friends record every transfer immediately. Each time
they pick a current suggestion and send as much of it as allowed.

## Expectation

An independent agent expected Bo to send Dev $100 and $50 and Cy
$75. Ana would send Cy $75 once. It also flagged that checking again
might change the pairings and take five payments.

## Rule

[Settlement suggestions](../../../design/rules-of-engagement.md#balances-and-settlement-suggestions)
minimize direct payments without a bank limit. After $75 to Dev, Ana
can cover the remaining $75 and Bo can pay Cy. After $100, neither debt
matches a credit. Two three-payment plans start with Ana paying Cy.
The smaller first amount wins, so Ana sends $25 to Cy and $50 to Dev.
That leaves Bo with $125 to send Cy in two installments.

## Comparison

In [`festival.ana_first`](cases.py) Ana pays first at the $100 limit.
The group finishes in four. Once Bo pays Dev $100, it takes five
regardless of who goes next.

| Order | What saves a payment |
| --- | --- |
| Tickets (`tickets.under_limit`) | Ana sends $74.99 first. Sending the maximum on each refreshed list takes 12 transfers in every order. |
| School fair (`fair.fifty`) | Either $49.99 or $50.01 as a limit throughout takes 11 transfers. Exactly $50 takes 12. |
| Ski trip (`ski.hal`) | At $100, paying any original pair rules out six transfers. Cy pays Hal first and the next five follow current suggestions. |

[Search bounds and proofs](notes.md) distinguish a poor first choice
from a result that holds for every order.

## Limit

The bank limit is hypothetical. These are partial transfers. The rule
allowing complete suggestions in any order still holds.
