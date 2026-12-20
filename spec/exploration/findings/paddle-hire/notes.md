# Why the opening comparison misses the mistake

## 2026-12-20 · Research · Dev pays the last line first

In a separate Python process, we changed just the comparison in the
[settlement search](../../../tabacus_rules/balances.py). We still
sorted the complete plans. We compared their lengths, then only
their first payments. When both matched, we kept the first plan
encountered.

All 40 accepted stories passed. Five of the 201 research stories
already caught this mistake. They were `seats.three_times` and the
four [ski club stories](../late-rental-bill/finding.md). Each caught
it on the initial suggestions.

In [both paddle replays](cases.py), the opening check at step 2
passed even with the shortcut. Step 4 failed on the six remaining
instructions. Ana’s and Cy’s amounts due were unchanged.

After Dev pays, the buyers owe $50, $20 and $50. The four cards
each need $30. No smaller set balances on its own. No single buyer
or pair of buyers owes a multiple of $30. Connecting all seven
people needs at least six payments, so both lists reach the minimum.

### Checking the cost with the shortcut still in place

We also ran through the public rules API without the intervening
assertion. At 16:01 Ana sends Gus $30. At 16:02 Dev sends Flo $50
and records it. At 16:03 Cy checks, sends his $20 and records it.
At 16:04 Ana records her $30. From then on we took the first
suggestion at each step through settlement.

With the original comparison Cy sent Flo $20. With the shortcut
he sent Gus $20. Both runs then had Ana sending Eli and Flo $10
each, Bo sending Eli $20 and Cy sending Hal $30. Only the second
run had Gus paying Flo $20. Each sender used the current list
at the time of sending. The times come from the story.
