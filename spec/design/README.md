# Tabacus

Tabacus helps people share expenses, understand what they owe and settle up with one another.

## Design philosophy

Shared finances should be understandable and predictable, even when circumstances change.

Members should be able to explain what they owe, how they arrived at that amount and why it changed.
They should be able to correct mistakes without losing track of what happened.

Tabacus is designed for people who know and trust one another.
It should accommodate the way people share expenses in practice, including uneven participation, informal agreements and settlement outside the app.

The [design principles](principles.md) explain how these goals guide decisions and tradeoffs across the product.

## Topics

The specification is organized by subject.
Each topic brings together related concepts, decisions and their rationale.

Start with [Groups and members](groups.md) and [The group ledger](ledger.md) to understand the foundations of Tabacus.

![[meta/topics.base]]

The [glossary](glossary.md) collects definitions from across the specification.

## Reading the specification

The specification describes how Tabacus should work.
Some decisions are yet to be implemented.

| Content | What it describes |
| --- | --- |
| Concepts and mechanisms | The vocabulary and underlying mechanics of Tabacus. |
| Rules | The behavior and invariants Tabacus must uphold. |
| Member experience | How members interact with Tabacus and how information is presented to them. |
| Expected usage | Our assumptions about how members typically behave. |
| Design priorities | Which situations Tabacus deliberately optimizes for and why. |

Rules appear under *Rules* or *Rules for …* headings, including their subsections.
They belong in [`tabacus_rules`](../tabacus_rules/__init__.py).

**Rules apply across their entire scope.**
Expected usage and design priorities guide tradeoffs.
Usage assumptions may change as we learn.

Approved design decisions and [accepted Casebook scenarios](../scenarios/README.md) are equally authoritative for the behavior they cover.

See [Writing the design specification](meta/writing.md) for editorial conventions.
