# Backend

We'll write the production server in Rust.
We're already familiar with Rust's web and database tools, so we can use them from the first release without learning a new stack.

The main reason to choose Rust is how it helps us change financial rules safely.
For example, [exact amounts](../spec/design/splits.md#exact-amounts) are valid only for one-off splits.
Rust lets us express that restriction in the types, so the compiler can reject a named split definition with exact amounts.

When we add a split method, exhaustive matching can also show us which calculations still need to handle it.
We accept longer compile times for that help during development.

## Web framework

We'll use Axum for the HTTP API.
Its typed application state lets the compiler check that handlers have access to the [database pool](database.md#rust-integration).
We can apply the same [access checks](identity-and-access.md#ongoing-access) to all protected routes and test them without starting a server.
Axum also works with Tower middleware, so we can reuse existing support for tracing and timeouts.
