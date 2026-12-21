# When two corrections arrive together

## 2026-12-17 · Research · A change to each person’s own nights

The host charges Maya and Jo $600 each. The cabin costs $1,200.
Each stayed three nights and each has two in the original agreement.
Before replay, an independent agent expected each person to want
both corrections kept and no further payment. It identified both
possible $120 transfers if only one correction took effect.

Both members submit complete weights at the same instant. Only
acceptance order or the final weights change.

| First weights, Maya / Jo | Second weights | Final suggestion |
| --- | --- | --- |
| 3 / 2 | 2 / 3 | Jo pays Maya $120 |
| 2 / 3 | 3 / 2 | Maya pays Jo $120 |
| 3 / 2 | 3 / 3 | None |

The [correction](../../../tabacus_rules/splits.py) replaces the
definition’s weights. At three nights out of five a person’s
share is $720. Their $600 card charge leaves $120 to pay. Each
history retains both changes in [acceptance order](../../../design/ledger.md#history).
No one acted on an intermediate suggestion.

A 2 / 3 submission could also be deliberate. We tested sequential
requests, without inferring intent or simulating server concurrency.

### Which checks distinguish the histories?

All 40 accepted stories and all 173 earlier research stories passed
four simulated mistakes. We ran them separately in memory.

| Simulated mistake | First failure in the new stories |
| --- | --- |
| Keep the first correction of this definition at a tied instant | All three, shares at step 16 |
| Let the higher recorder ID win that tie | Maya last, shares at step 16 |
| Skip recalculation when the new ratio matches the initial ratio | Both three, shares at step 16 |
| Apply both corrections but overwrite the earlier correction in history with the last one | History at step 24 in the first two stories and 23 in the third |

The [accepted tied edits](../../../scenarios/groups/test_history.py)
are payments. The [accepted split correction](../../../scenarios/splits/test_corrections.py)
changes a definition once.

## 2026-12-17 · Research · An earlier timestamp on the last edit

In `nights.earlier_clock` Jo supplies 09:59:59.999999 UTC after Maya
supplies 10:00. The [Circle](../../../tabacus_rules/groups.py) accepts
both in that order. Jo’s share rises from $480 to $720. All 40 accepted
and 191 earlier research stories passed each isolated mistake.

| Simulated change | First failing check in `nights.earlier_clock` |
| --- | --- |
| Preserve the previous weights when a correction of the same definition has an earlier timestamp | Step 16, Jo still has a $480 share and Maya owes her $120 |
| Sort the history by the supplied UTC instant, leaving the weights alone | Step 24, history order |
| Truncate the stored instant to milliseconds | Step 24, exact history |

### What the receipt calls original

We checked events 1, 3 and 4 using the original `viewer.render` and
the receipt function in `spec/tabacus_tools/viewer/assets/history.js`
at `106e837` in Node with a document stand-in.
“Original agreement” at event 4 showed the previous edit (60/40 or
40/60), while event 1 retained 50/50. The earlier-clock story also
showed Maya at 10:00 before Jo at 09:59:59.999999. This display check
was separate from Casebook verification.

## 2026-12-20 · Research · A single card amount on a replacement receipt

The [charge correction](../../../design/expenses.md#corrections)
retains a sole payer when no new payer arrangement is supplied.
A [replacement allocation](../../../tabacus_rules/expenses.py)
must name at least one payer and cover the whole charge.

I tried three separate changes. All 40 accepted scenarios and the
210 research stories present at the start of this run passed each
one. In `delivery.one_card_amount` the initial $80 entry and Bo’s
$40 payment stand until Cy supplies the complete $100.

| Simulated mistake | First difference |
| --- | --- |
| Treat an empty allocation as an omitted one | Step 4 accepts the $100 correction and credits Maya. |
| Convert a single amount to a sole payer before checking the sum | Step 10 accepts Cy’s $90 and gives him $100 in credit. |
| Keep the original payer when the replacement lists just one amount | Step 17 leaves Cy settled with $100 missing. |

The [accepted increase](../../../scenarios/expenses/test_charge_corrections.py)
leaves the payer arrangement untouched.
