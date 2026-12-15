# The Tabacus specification

This is where we work out how Tabacus should behave.

We express product decisions in plain language, implement them in Python,
and demonstrate them through executable examples.

We also actively look for situations where those decisions might surprise
someone.

## Getting started

| I want to… | Start here |
| --- | --- |
| Understand how Tabacus works | [Rules of engagement](tabacus-rules-of-engagement.md) |
| See examples of how people use it | [Casebook scenarios](scenarios/README.md) |
| Explore an idea or review outstanding product questions | [Exploration and review](exploration/README.md) |
| Understand the financial calculations | [Python reference model](tabacus_rules/__init__.py) |
| Understand how stories are executed | [Casebook framework](casebook/README.md) |

## How we define behavior

Three complementary parts describe Tabacus.

```mermaid
flowchart TD
    accTitle: How Tabacus defines behavior
    accDescr: The rules define intended behavior. Casebook scenarios illustrate those rules and verify the Python model.

    rules[Rules of engagement] -->|Implemented by| model[Python reference model]
    rules -->|Illustrated by| stories[Casebook scenarios]
    stories -->|Verify| model
```

### Rules of engagement

The written product specification.

It explains what members can do, how their money is accounted for, and what
they can expect from Tabacus.

It also records important design choices, their rationale, and consequences
worth considering when designing the user experience.

### Reference model

A Python implementation of the financial and ledger rules.

Given a group and its history, the reference model calculates expense
shares, member balances and suggested payments.

It provides a common reference against which application implementations
can be developed and verified.

### Casebook

A collection of authoritative, executable stories demonstrating the
behavior we intend to preserve.

For example, Jo owes Maya $400 for rent. She pays $250. The Casebook checks
that Jo still owes $150, Maya can collect $150, and Tabacus suggests the
remaining payment.

These stories also serve as regression tests.

## How the pieces fit together

```mermaid
flowchart TD
    accTitle: How the specification fits together
    accDescr: The Casebook framework runs accepted scenarios against the reference model. Review compares the results with the written rules.

    rules[Rules of engagement] -->|Illustrated by| cases[Accepted scenarios]
    cases -->|Run by| framework[Casebook framework]
    framework -->|Exercises| model[Reference model]
    rules -->|Product intent| review([Exploration and review])
    model -->|Observed behavior| review
```

Each component answers a different question.

| Component | Question |
| --- | --- |
| Rules of engagement | What should happen, and why? |
| Reference model | What actually happens given these inputs? |
| Accepted scenarios | Which specific behaviors have we committed to preserving? |
| Casebook framework | How do we reproduce and verify those behaviors? |
| Exploration | What might we have overlooked? |
| Review | What should we do about what we've learned? |

### When they disagree

The written rules express product intent. The reference model makes that
intent executable. Accepted scenarios establish concrete examples of the
intended behavior.

A disagreement between them deserves investigation.

The implementation may contain a mistake. The written rule may be ambiguous.
An accepted scenario may embody an assumption we've since reconsidered.

We resolve these disagreements by understanding the consequences,
establishing the intended behavior and bringing the relevant parts of the
specification back into agreement.

### Scope

The written rules describe a broader product than the reference model
currently implements.

For example, the written specification describes both Circles and Trips.
The reference model currently focuses on Circles.

An unsupported operation represents a capability gap. An implemented
operation behaving differently from the written rule represents a
potential contradiction.

## How we improve behavior

A rule can be mathematically correct, internally consistent and still
produce a surprising experience for a member.

We use exploration to discover those situations and review to decide what
to do about them.

```mermaid
flowchart TD
    accTitle: How exploration improves the rules
    accDescr: Exploration produces findings. The owner and reviewer discuss the findings. Approved changes inform the next exploration.

    rules([Current rules]) --> explore[Explore]
    explore -->|Findings| review[Review together]
    review -->|Approved changes| rules
```

Exploration produces evidence. Review turns that evidence into product
decisions.

Once a decision is implemented and verified, its rationale and examples live
alongside the rules they explain. The research that led to it can be retired.

See [Exploration and review](exploration/README.md) to get started.

## The reference model

A Circle begins with its founding members and an empty history.

Each accepted change produces a new snapshot of the group. Previous
snapshots remain available, allowing us to inspect the consequences of
any individual change.

```mermaid
flowchart TD
    accTitle: How a Circle handles a proposed change
    accDescr: An accepted change creates a new snapshot. A rejection leaves the current snapshot intact. The snapshot determines shares, balances and suggested payments.

    change([Proposed change]) --> valid{Valid?}
    valid -->|Yes| next([New snapshot])
    valid -->|No| same([Same snapshot])
    next --> view["Expense shares<br/>Member balances<br/>Suggested payments"]
    same --> view
```

### Rule families

| Module | Responsibility |
| --- | --- |
| [Groups](tabacus_rules/groups.py) | Membership, accepted changes and history |
| [Splits](tabacus_rules/splits.py) | Agreements about how expenses are shared |
| [Expenses](tabacus_rules/expenses.py) | Merchant charges, contributions and corrections |
| [Payments](tabacus_rules/payments.py) | Money transferred between members |
| [Balances](tabacus_rules/balances.py) | Expense allocation, balances and settlement suggestions |

The [package guide](tabacus_rules/__init__.py) introduces the Python API.

## Development

The project uses Python 3.15 or later and [uv](https://docs.astral.sh/uv/).
The reference model itself uses the Python standard library.

### Set up the environment

From `spec/`, install the project and its development dependencies.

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

### Run a particular collection

```console
uv run --locked python -m pytest tests/rules/
uv run --locked python -m pytest tests/casebook/
uv run --locked python -m pytest scenarios/
```

### Run a particular story

```console
uv run --locked python -m pytest scenarios/ -k partial_rent
```

To list the available stories, use pytest's collection mode.

```console
uv run --locked python -m pytest scenarios/ --collect-only -q
```

Exploration findings are verified separately using the
[research tools](tabacus_tools/README.md).

## Documentation conventions

Document public types and functions where they are defined.

Explain what a caller can rely on, when changes take effect and what they
preserve. Keep terminology consistent with the rules of engagement.

Use short, deterministic examples in docstrings. Put multi-step stories in
the Casebook.

When a design choice is consequential or unintuitive, preserve its
rationale alongside the rule or scenario it explains.
