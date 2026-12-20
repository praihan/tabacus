# Why the first choice matters

## 2026-12-20 · Research · The unique shortest plan

Three payments would require three exact matches. Four payments
among six people must leave at least two separate sets of people
who settle within their set. Connecting everyone would take five.
Every set needs at least three people since no two balances cancel.
That leaves two sets of three.

The only two debts adding up to one credit are $10 and $20 against
$30. The other three people settle $45 against $21 and $24. In each
set one person has to pay or receive both transfers. This fixes all
four instructions regardless of member order.

### Isolated test

In a separate Python process we replaced the settlement search in
memory. Each step paired the largest remaining debt with the largest
remaining credit and transferred the smaller amount. Higher member ID
won ties on either side. We sorted the result in the usual order.
All 40 accepted stories passed. Both rink stories caught the switch
at step 2, the first check of suggestions.

At the rink no amounts tie during that calculation. The shortcut
picks Cy to Flo $30, Bo to Eli $20, Cy to Dev $15, Ana to Dev $6
and Ana to Eli $4. No transfer matches a complete instruction on
the four-payment list. In five independent runs through the unmodified
public API, starting with each of those five transfers in turn left
four suggestions every time. The comparison replays the second
choice first, as members may pay in any order.
