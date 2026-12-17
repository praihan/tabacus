# The Tabacus specification

The specification describes how Tabacus should behave.

The written rules and accepted scenarios are equally authoritative. The
Python reference model implements that behavior and lets us investigate
its consequences.

## How the pieces fit together

| Component | Responsibility |
| --- | --- |
| [Rules of engagement](tabacus-rules-of-engagement.md) | Explain product behavior and the reasoning behind it |
| [Accepted scenarios](scenarios/README.md) | Demonstrate behavior we intend to preserve |
| [Python reference model](tabacus_rules/__init__.py) | Calculate expense shares, balances and suggested payments |
| [Casebook](casebook/README.md) | Execute stories and check their expectations |
| [Research tools](tabacus_tools/README.md) | Investigate, verify and explain observed behavior |

```mermaid
flowchart TD
    accTitle: How the Tabacus specification fits together
    accDescr: Written rules and accepted scenarios establish intended behavior. Casebook checks the Python model against scenario expectations. Research informs future product decisions.

    subgraph intent["Intended behavior"]
        rules[Rules of engagement]
        scenarios[Accepted scenarios]
    end

    rules -->|Implemented by| model[Python reference model]
    scenarios -->|Executed by| casebook[Casebook]
    casebook -->|Exercises| model
    casebook --> results[Recorded outcomes]
    results --> review[Exploration and review]
    review -->|Approved decisions| intent
```

Start with [the rent story](scenarios/README.md#reading-a-story) to see
how an executable example connects a member's actions to the expected
outcome.

## Scope and disagreements

The written rules cover Circles and Trips. The Python model currently
focuses on Circles.

When supported behavior contradicts the written rules or an accepted
scenario, examine all three. Correct implementation errors directly.
Resolve ambiguous or conflicting product expectations together.

[Exploration and review](exploration/README.md) helps us investigate
these disagreements, surprising consequences and gaps in coverage.

## Development

Use Python 3.15+, [uv](https://docs.astral.sh/uv/),
[just](https://just.systems/) and Node.js 20+.

Run `uv sync --locked` in `spec/` to set up the Python environment.

Run **`just check`** from the repository root or `spec/` for the full suite.

### Run from this directory

| Command | What it checks |
| --- | --- |
| `just test` | Python tests and accepted Casebook scenarios |
| `just doctest` | Examples in the model, Casebook and research tools |
| `just lint` | Ruff lint |
| `just format-check` | Formatting without rewriting files |
| `just typecheck` | Python types |
| `just viewer` | Viewer JavaScript |
| `just findings` | Reproducibility of completed findings |

From the repository root, add `spec` to individual commands, as in
`just spec test`.

Use `just format` from this directory to apply formatting.

The findings check skips `WIP-` folders. It reports reproducible unmet
expectations for review. Broken stories or inconsistent replays fail the check.
