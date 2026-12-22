# Database

We'll use PostgreSQL for the Tabacus backend.
Foreign keys can ensure that a payment references members of its own group.
Transactions let us save a correction and its [history](../spec/design/ledger.md#history) together, so a failure can't leave one without the other.

## Rust integration

We'll use SQLx to access PostgreSQL from Rust.
Writing SQL directly makes it clear which records a ledger correction reads and writes while keeping the financial rules in Rust.
SQLx's query macros check static SQL against the schema at compile time, so a renamed column can surface as a build error.
SQLx also provides connection pooling, migrations and isolated PostgreSQL databases for integration tests.

## Hosting

We'll run PostgreSQL alongside the [backend](backend.md) on Railway's Hobby plan.
The backend can reach the database over Railway's private network.
Sharing the plan's included usage should keep costs low at our [expected scale](architecture.md).

## Recovery

We can tolerate losing a few hours of changes in a catastrophic failure.
We've deferred backup planning and setup, so we could still lose all stored data.
