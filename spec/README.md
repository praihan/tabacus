# The Tabacus specification

The specification describes how Tabacus should behave and gives us a way
to investigate whether it behaves as intended.

## Product intent and evidence

**Approved design decisions and accepted scenarios are equally authoritative
for the behavior they cover.**

The design documents explain how Tabacus should work and why. Accepted
scenarios make those decisions concrete through executable stories.

The reference model implements the financial rules. Research helps us
investigate the consequences of those rules and discover situations we
may have overlooked.

| Source | What it establishes |
| --- | --- |
| Approved design decisions | Intended behavior and rationale |
| Accepted scenarios | Intended behavior in concrete situations |
| Reference model | Currently implemented behavior |
| Research findings | Observed consequences of the implementation |

A surprising outcome may reveal an implementation error, an ambiguity in
the specification or an opportunity to improve the product.

Research informs product decisions. **Changes to intended behavior
require explicit approval.**

## How the pieces fit together

```mermaid
flowchart TD
    accTitle: How the Tabacus specification fits together
    accDescr: Design decisions and accepted scenarios establish product intent. Casebook checks the reference model against expectations. Exploration and review inform future product decisions.

    subgraph intent[Product intent]
        design[Design decisions]
        scenarios[Accepted scenarios]
    end

    design -->|Financial rules| model[Reference model]
    scenarios -->|Stories and expectations| casebook[Casebook]
    model -->|Observed behavior| casebook

    casebook --> results[Recorded outcomes]
    results --> review[Exploration and review]
    review -->|Approved decisions| intent
```

| Component | Responsibility |
| --- | --- |
| [Product design](design/README.md) | Describe how Tabacus should work and why |
| [Accepted scenarios](scenarios/README.md) | Demonstrate behavior we intend to preserve |
| [Reference model](tabacus_rules/README.md) | Implement financial rules and calculations |
| [Casebook](casebook/README.md) | Execute stories and check expectations |
| [Research tools](tabacus_tools/README.md) | Verify, compare and present recorded outcomes |
| [Exploration and review](exploration/README.md) | Investigate consequences and inform product decisions |

## Following a payment through the specification

Suppose Maya pays $1,000 in rent. Under their agreement, Jo covers 40%
and owes Maya $400.

Jo sends Maya $250. What should Tabacus show?

- The [payment rules](design/payments.md#amounts) explain how a partial
  payment affects the outstanding debt.
- The [accepted scenario](scenarios/README.md#rent) establishes that Jo
  should still owe $150 and Maya should have $150 to collect.
- The [reference model](tabacus_rules/README.md) calculates the resulting
  balances and suggests that Jo pay Maya $150.
- [Casebook](casebook/README.md) checks that the calculated outcome
  matches the expectation.

We can use the same machinery to investigate a new question. What happens
if Maya corrects the rent agreement after Jo has paid?

[Exploration and review](exploration/README.md) helps us reproduce the
outcome, understand its consequences and decide whether anything should change.

## Scope and disagreements

The [product design](design/README.md#topics) covers Circles and Trips.
The reference model currently implements a subset of the
[rules](design/README.md#reading-the-specification), focusing on Circles.

Design principles, expected usage and decisions about the member
experience can stand on their own in the design documents.

When the model disagrees with an approved rule or accepted scenario,
compare all three.

- Correct implementation errors when the intended behavior is clear.
- Investigate ambiguous or contradictory expectations before resolving them.
- Preserve correct behavior that may surprise members and consider
  whether the product should explain it better.

## Development

Use Python 3.15+, [uv](https://docs.astral.sh/uv/) and [just](https://just.systems/).

Run `uv sync --locked` in `spec/` to set up the Python environment.

Run **`just check`** from the repository root or `spec/` for the standard
verification suite.

CI also runs a separate browser check for the viewer. To run it locally,
install Chromium once with `uv run --locked playwright install --only-shell chromium`
in `spec/`, then run `just viewer-browser`.

### Run from this directory

| Command | What it checks |
| --- | --- |
| `just test` | Python tests and accepted Casebook scenarios |
| `just doctest` | Examples in the model, Casebook and research tools |
| `just lint` | Ruff lint |
| `just format-check` | Formatting without rewriting files |
| `just typecheck` | Python types |
| `just findings` | Reproducibility of completed findings |
| `just viewer-browser` | Generated walkthroughs in offline Chromium |

From the repository root, add `spec` to individual commands, as in
`just spec test`.

Use `just format` from this directory to apply formatting.

The findings check skips `WIP-` folders. It reports reproducible unmet
expectations for review. Broken stories or inconsistent replays fail the check.
