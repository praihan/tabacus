# HTTP API

## REST design

We'll design REST resources and operations around what members want to accomplish.
For example, a group's [settlement plan](../spec/design/settlement.md) answers “Who should pay whom?”
Exposing the calculated plan as a resource lets both clients show the same suggestions without duplicating the settlement rules.

We'll name each operation for its purpose and use standard HTTP methods, status codes and headers to express its behavior.
We'll design request, response and error types around what clients need to send and receive.
This lets us change our database tables and internal Rust types independently of the public API.

## OpenAPI

We'll use `utoipa` to generate the OpenAPI specification from Rust API types and annotations on [Axum handlers](backend.md#web-framework).
This keeps the contract alongside its implementation and gives both clients a single specification for code generation.

We've deferred the choice of TypeScript and Swift client generators.
