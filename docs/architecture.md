# Architecture

We expect fewer than 50 users initially.
We want to ship quickly, keep recurring costs low and retain confidence that we can change the financial rules safely.

## Clients and server

We plan to release a TypeScript web app first, with a native iOS app following soon after.
Both clients will use the same [HTTP API](api.md), served by the [backend](backend.md) on Railway.
This gives us one place to calculate what members owe and enforce [who can change the ledger](../spec/design/ledger.md#who-can-change-the-ledger).

## Independent implementations

The production backend and the [Python reference model](../spec/tabacus_rules/README.md) will share no implementation code.
This keeps the model useful for exploring the rules independently and lets us compare how the two implementations handle the same cases.
