# The Tabacus specification

The specification describes how Tabacus should behave.

Approved design decisions and accepted scenarios are equally authoritative
for the behavior they cover. The Python reference model lets us
investigate the consequences of the rules it implements.

For the product design, open `spec/design/` as an Obsidian vault and
start with the [design index](design/README.md). Backlinks connect design
topics. [Accepted scenarios](scenarios/README.md) and
[research findings](exploration/README.md) remain in the repository
outside the vault.

## How the pieces fit together

| Component | Responsibility |
| --- | --- |
| [Product design](design/README.md) | Explain the rules, member experience and rationale by topic, with principles for tradeoffs across topics |
| [Accepted scenarios](scenarios/README.md) | Demonstrate behavior we intend to preserve |
| [Python reference model](tabacus_rules/__init__.py) | Calculate expense shares, balances and suggested payments |
| [Casebook](casebook/README.md) | Execute stories and check their expectations |
| [Research tools](tabacus_tools/README.md) | Investigate, verify and explain observed behavior |

```mermaid
flowchart TD
    accTitle: How the Tabacus specification fits together
    accDescr: Design documents and accepted scenarios establish product intent. Casebook checks the Python model against scenario expectations. Research informs future product decisions.

    subgraph intent["Product intent"]
        subgraph design["Product design"]
            principles[Design principles]
            rules[Rules by topic]
            experience[Member experience]
        end
        scenarios[Accepted scenarios]
    end

    rules -->|Implemented in part by| model[Python reference model]
    scenarios -->|Executed by| casebook[Casebook]
    casebook -->|Exercises| model
    casebook --> results[Recorded outcomes]
    results --> review[Exploration and review]
    review -->|Approved decisions| intent
```

Start with [the rent story](scenarios/README.md#rent) to see
how an executable example connects a member's actions to the expected
outcome.

## Scope and disagreements

The [design topics](design/README.md#topics) cover Circles and
Trips. Each topic’s [Rules sections](design/README.md#reading-the-specification)
describe behavior for the Python model, which currently focuses on Circles.
Decisions about presentation can stand on their own in the design documents.

When the model disagrees with a rule or accepted scenario, compare all
three. Correct implementation errors directly. Resolve ambiguous or
conflicting product expectations together.

[Exploration and review](exploration/README.md) helps us investigate
these disagreements, surprising consequences and gaps in coverage.

## Development

Use Python 3.15+, [uv](https://docs.astral.sh/uv/),
[just](https://just.systems/) and Node.js 20+.

Run `uv sync --locked` in `spec/` to set up the Python environment.

Run **`just check`** from the repository root or `spec/` for the full suite.

The viewer CI job also runs a separate browser check. For local use, run
`uv run --locked playwright install --only-shell chromium` once in `spec/`,
then `just viewer-browser`.

### Run from this directory

| Command | What it checks |
| --- | --- |
| `just test` | Python tests and accepted Casebook scenarios |
| `just doctest` | Examples in the model, Casebook and research tools |
| `just lint` | Ruff lint |
| `just format-check` | Formatting without rewriting files |
| `just typecheck` | Python types |
| `just viewer` | Viewer JavaScript |
| `just viewer-browser` | Generated walkthroughs in offline Chromium |
| `just findings` | Reproducibility of completed findings |

From the repository root, add `spec` to individual commands, as in
`just spec test`.

Use `just format` from this directory to apply formatting.

The findings check skips `WIP-` folders. It reports reproducible unmet
expectations for review. Broken stories or inconsistent replays fail the check.
