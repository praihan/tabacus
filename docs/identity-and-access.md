# Identity and access

## Sign-in

We'll use Auth0 for authentication.
Its free plan covers the web and native iOS apps at our expected scale.
Configurable session lifetimes matter for members who may go weeks between visits.

We'll launch with Google sign-in and add Sign in with Apple later.
Starting with one provider keeps the first web release independent of the iOS launch.

## Account identity

We'll design each [Tabacus account](../spec/design/groups.md#account-links) to support multiple sign-in identities from the outset.
Someone who joins with Google should be able to add Apple later without losing their group memberships, even if Apple supplies a private relay address.

## Ongoing access

An email allowlist keeps Tabacus private.
It applies to returning users as well as new ones, so removing someone from the list withdraws their access even if they already have an account.
