# Writing the design specification

Write a precise, human-readable specification using the language of the product.

A reader should be able to understand how Tabacus behaves, why it behaves that way and which considerations should guide future decisions.

## What belongs here

The [design documents](../README.md) capture agreed product decisions and the reasoning behind them.
Include concepts, underlying mechanisms, rules, member experience, expected usage and design priorities.

**Keep the design specification self-contained.**
Readers should be able to understand the product without consulting the rest of the repository.

Link freely between documents within `spec/design/`.
Keep examples self-contained and references to implementation files, executable scenarios and test coverage outside this directory.

Keep implementation details, research findings and unresolved proposals outside the design documents.

## Organizing topics

Organize documents by subject.
Keep closely related decisions, their rationale and their consequences together.

Choose headings that make sense for the subject.
A topic may introduce several concepts, describe multiple mechanisms and contain several independent sets of rules.

Give readers enough context to understand each section independently.
Repeat information where it helps readers follow the reasoning and link generously across topics.

Keep individual explanations concise.
Let the specification grow with the product.

## Writing decisions

Prefer declarative prose.
Identify actors, conditions, effects and preserved state where relevant.

Explain meaningful tradeoffs and keep rationale alongside each decision.
Describe enough of the reasoning that someone revisiting a decision can understand what motivated it.

### Rules

Reserve `Rules` and `Rules for …` headings for behavior and invariants belonging in `tabacus_rules`, including those yet to be implemented.

Use these headings at any depth and as often as necessary.
A Rules section includes all its subsections.

Give complex rules as much structure and explanation as they require.
Use prose, tables, equations and diagrams where appropriate.
Keep supporting rationale and examples close to the rules they explain.

Keep other design decisions outside Rules sections.

### Member experience

Describe presentation, interaction, terminology and navigation under descriptive headings.
Explain what members see, what they can do and how Tabacus communicates the consequences of their actions.

### Expected usage

Document assumptions about typical member behavior when they could meaningfully influence design decisions.

Describe the circumstances, how members are likely to behave and why that matters.
Distinguish common situations from unusual ones where frequency informs a tradeoff.

Place these assumptions alongside the decisions they inform.
Use `[!abstract] Expected usage` callouts.
Add a qualifier to the title when useful, such as *Expected usage · Trips*.

> [!abstract] Expected usage · Trips
> Members typically record expenses throughout a Trip and settle up once most expenses are in.
> Individual members may complete their transfers several days apart.

### Design priorities

Explain which situations Tabacus deliberately optimizes for, what tradeoffs that entails and why.
Distinguish a prediction about member behavior from a decision about how much weight to give it.

> [!example]- Expected usage and design priorities
> We expect most groups to have fewer than ten members.
> This is an assumption about expected usage.
>
> Tabacus should comfortably accommodate groups of up to twenty members.
> This is a design priority.
>
> Neither establishes a maximum group size.

## Terminology

The [glossary](../glossary.md) teaches the Tabacus conceptual model.
Include core concepts, vocabulary specific to Tabacus and terms a newcomer might otherwise confuse.

Explain properties, states, operations and calculation details alongside the concepts they describe.
Give a detail its own glossary entry when it captures an important distinction.

### Defining terms

- Use one term consistently for each concept.
  Distinguish concepts that everyday language can blur, such as a participant’s relative weight and their monetary share.
- Define related terms together when the distinction matters.
- Prefer definitions that remain understandable when read independently.
  Include consequences essential to distinguishing related concepts.
- Keep supporting rules, rationale and other consequences close to the definition.
- When introducing a term from another topic, link to the section that defines it.
  Restate its meaning where helpful.
- Keep behavioral constraints and invariants under Rules.

> [!example]- Choosing glossary entries
> A payer can cover an expense without being a participant in its split.
> Both terms merit definitions because everyday language can blur the distinction.
>
> The applied amount of a payment can differ from the amount transferred.
> This distinction merits a glossary entry.
>
> A payment date needs only a local explanation.

> [!info]- How the glossary collects definitions
> The glossary extracts definitions from topic documents and links each entry to its source.
> It quotes the defining line or table row and displays duplicate definitions together for comparison.
>
> - Reserve inline bold for glossary terms where you define them, preferably in the singular.
> - Keep definitions outside callouts and code blocks.
> - Use plain text for local explanations that do not warrant glossary entries.
> - In definition tables, put the term or condition in the first column, its meaning in the second and any constraints or consequences in subsequent columns.
> - Use leading and trailing pipes and avoid pipes within cells.

## Formatting

Write one sentence per line.
Let the editor handle visual wrapping.
Use blank lines to separate paragraphs.

Use relative Markdown links and short, unique heading targets.

Use italics for interface labels.
You may bold a complete sentence to highlight an important consequence.

### Examples and callouts

Use concrete, realistic examples.
Keep examples close to the behavior they illustrate.

**The specification must remain complete with every example collapsed.**

| Callout | Purpose |
| --- | --- |
| `[!example]-` | An example, collapsed by default. |
| `[!example]+` | An example that materially improves understanding when expanded. |
| `[!abstract] Expected usage` | Assumptions about member behavior. |
| `[!note]` | A surprising consequence worth drawing attention to. |

### Diagrams and mathematics

Use Mermaid diagrams to clarify relationships, processes and transitions.
Use mathematical notation where it makes calculations easier to understand.
Accompany diagrams and equations with enough prose to explain their significance.

## Obsidian

Open `spec/design/` in Obsidian.

Give each topic a `scope` property containing a short list of subjects.

```yaml
---
scope: Charges, contributions, shares and refunds
---
```

The property identifies topics for the [topic index](../README.md#topics) and glossary and helps agents locate relevant documents.
The glossary requires Dataview with JavaScript queries enabled.
