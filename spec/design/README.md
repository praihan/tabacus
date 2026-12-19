# Product design

These documents specify how Tabacus works and the reasoning behind its design.
The [design principles](principles.md) guide decisions and tradeoffs across the product.

Approved design decisions and [accepted Casebook scenarios](../scenarios/README.md) are equally authoritative.
Implementation details, [research findings](../exploration/README.md) and unresolved proposals belong outside this directory.

## Topics

Start with [Groups and members](groups.md) and [The group ledger](ledger.md) to understand the foundations of Tabacus.
The [glossary](glossary.md) links each term to its definition and requires Dataview with JavaScript queries enabled.

![[topics.base]]

## Conventions

Organize documentation by subject.
Keep related decisions, their rationale and their consequences together.

| Content | Convention |
| --- | --- |
| **Concepts and mechanisms** | Explain the vocabulary, conceptual models and underlying mechanisms needed to understand the product. |
| **Rules** | Specify invariants and behavior belonging in [`tabacus_rules`](../tabacus_rules/__init__.py), including those yet to be implemented. Use `Rules` or `Rules for …` headings at any depth. |
| **Member experience** | Describe presentation, interaction, terminology and navigation under descriptive headings. |
| **Expected usage** | Document revisable assumptions about typical member behavior and the decisions they inform. Use `[!abstract] Expected usage` callouts. |
| **Design priorities** | Explain which situations Tabacus deliberately optimizes for and why. |

A Rules section includes its subsections.
Keep other kinds of design decisions outside Rules sections.

Usage assumptions and priorities guide tradeoffs.
Rules apply across their entire scope.

## Writing

Write a precise, human-readable specification using the language of the product.

- Prefer declarative prose.
  Identify actors, conditions, effects and preserved state where relevant.
- Explain meaningful tradeoffs and keep rationale inline with each decision.
- Give readers enough context to understand each section on its own and link generously across topics.
- Keep individual explanations concise.
  Let the documentation grow with the product.
- Use concrete, realistic examples.
  The specification must remain complete with every example collapsed.

### Terminology

When a term has a specific meaning in Tabacus, define it in the topic that explains the concept.
Use precise, natural language in prose, lists or tables.

- Bold the term where you define it, preferably in the singular.
  Define related terms together when the distinction matters.
- Use one term consistently for each concept.
  Distinguish concepts that everyday language can blur, such as a participant’s relative [weight](splits.md#methods) and their monetary [share](expenses.md).
- When introducing a term from another topic, link to the section that defines it.
  Restate its meaning where helpful for local reasoning.
- Keep behavioral constraints and invariants under Rules.

Reserve inline bold for definitions.
You may bold a complete sentence to highlight an important consequence.
Use italics for interface labels.

The [glossary](glossary.md) quotes the line containing each definition and links to its section.
Write each definition so it makes sense in isolation.
Keep definitions outside callouts and code blocks.
The glossary flags duplicate definitions and displays them together for comparison.

In definition tables, put the [term](expenses.md#recording) or [condition](balances.md#calculation) in the first column, its meaning in the second and any constraints in subsequent columns.
Use leading and trailing pipes and avoid pipes within cells.

### Formatting

- Write one sentence per line.
  Let the editor handle visual wrapping.
  Use blank lines to separate paragraphs.
- Give each topic a `scope` property with a short list of subjects.
  It identifies topics for the table and glossary and helps agents find relevant documents.
- Use `[!example]-` callouts for examples.
  Use `[!example]+` when an expanded example improves understanding.
- Reserve `[!note]` for surprising consequences.
- Use Mermaid diagrams and mathematical notation where they clarify relationships or calculations.
- Use relative Markdown links and short, unique heading targets.
