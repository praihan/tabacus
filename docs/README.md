# Tabacus technical decisions

These documents record how we plan to build Tabacus and why.
Start with the [architecture](architecture.md) for an overview of the clients, backend and Python reference model.

- [Backend](backend.md) explains why we chose Rust and Axum for the production server.
- [HTTP API](api.md) covers REST design and how we generate the OpenAPI specification with `utoipa`.
- [Database](database.md) covers PostgreSQL, SQLx, hosting on Railway Hobby and data recovery.
- [Identity and access](identity-and-access.md) covers sign-in, Tabacus accounts and who can use the app.

The [approved product design](../spec/design/README.md) and [accepted Casebook scenarios](../spec/scenarios/README.md) define the behavior the implementation must preserve.
