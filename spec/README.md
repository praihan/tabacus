# The Tabacus specification

This directory describes how Tabacus should behave. We write product
rules in plain language, implement them in Python and check the results
with executable stories.

## How the pieces fit together

| Where to look | What it covers |
| --- | --- |
| [Rules of engagement](tabacus-rules-of-engagement.md) | What members can expect and the reasoning behind product decisions |
| [Python reference model](tabacus_rules/__init__.py) | How a Circle’s history determines expense shares, balances and suggested payments |
| [Accepted scenarios](scenarios/README.md) | Executable examples of behavior we intend to preserve |
| [Casebook](casebook/README.md) | The framework that runs accepted scenarios and research examples |
| [Exploration and review](exploration/README.md) | How we investigate surprising outcomes and decide what to change |

```mermaid
flowchart TD
    accTitle: How the specification fits together
    accDescr: The rules guide the Python model and accepted scenarios. Casebook runs stories against the model. Review uses the outcomes and the written rules to decide what should change.

    rules[Rules of engagement] -->|Implemented by| model[Python reference model]
    rules -->|Illustrated by| stories[Accepted scenarios]
    stories -->|Run by| casebook[Casebook]
    casebook -->|Exercises| model
    casebook -->|Recorded outcomes| review[Review]
    rules -->|Product intent| review
    review -->|Approved decisions| rules
```

The rent example shows how a story checks what Jo still owes after a
partial payment and whom Tabacus suggests she pay. [Read the rent story](scenarios/README.md#reading-a-story)

## Scope and disagreements

The written rules cover Circles and Trips. The Python model currently
focuses on Circles. A missing operation is a capability gap.

When behavior the model supports disagrees with a written rule or an
accepted scenario, check all three. The rule may be ambiguous, the model
may have a bug, or the scenario may reflect an outdated assumption.
Agree on the intended behavior, then bring the relevant parts of the
specification into agreement.

## Exploration and review

Exploration records member surprises, possible rule contradictions and
gaps in Casebook coverage as reproducible findings. In review, we use
those findings to discuss the implications and decide what to change.
Once an approved change is in place and verified, the findings it
resolves can be retired.

## Development

Use Python 3.15 or later and [uv](https://docs.astral.sh/uv/).
Install the project and its development dependencies from `spec/`.

```console
uv sync --locked
```

### Run from this directory

Run the tests, lint, formatting and type checks from `spec/`.

```console
uv run --locked python -m pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked ty check
```

Check completed findings separately from pytest. Import `research` from
[`tabacus_tools`](tabacus_tools/README.md#starting-and-completing-a-finding)
and inspect the issues returned by `research.verify_all()`. It skips work in progress.

## Documentation conventions

### Python and Casebook

Document public types and functions where they’re defined. Explain what
callers can rely on, when changes take effect, and what an operation
preserves. Use terminology consistent with the rules of engagement.

Use short, deterministic examples in docstrings and multi-step stories in
Casebook. Record the rationale for consequential or unintuitive design
choices alongside the relevant rule or scenario.

### READMEs and filenames

Use `README.md` to explain what a directory is for, how it fits into the
repo, and where to start. Name other guides for their subject or task,
using lowercase words joined by hyphens, as in `writing-findings.md`.
Put each agent workflow in its skill’s `SKILL.md`.
