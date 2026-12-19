# A bill dated after both payments

## 2026-12-17 · Research · Three ways to delay the January invoice

We varied the inputs to the current view while retaining acceptance
history. All 40 accepted and 180 earlier research stories passed each
change. The cutoff was the latest UTC recording day unless noted.

| Simulated mistake | First difference in the [workshop replays](cases.py) |
| --- | --- |
| Exclude later definitions | January 5 kept the old agreement at step 15. The control passed. |
| Omit future bills from balances but keep their breakdowns | Both lost Jo’s $450 suggestion at step 3. |
| Cap the bill date for agreement selection at the day the bill was recorded in UTC | January 5 kept the old agreement at step 15. The control passed. |

Using the old agreement left Lee settled in both simulations.
