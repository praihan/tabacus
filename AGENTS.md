# Working on Tabacus

## Product decisions

Approved [design decisions](spec/design/README.md) and
[accepted Casebook scenarios](spec/scenarios/README.md) are equally
authoritative for the behavior they cover. The Python reference model
should reflect the rules and scenarios it supports.

Research findings describe observed behavior. They do not establish intended behavior.

| Situation | Response |
|---|---|
| The model contradicts agreed behavior | Correct the implementation independently. |
| Product intent is unclear or contradictory | Investigate consequences, explain alternatives and recommend an answer. Seek explicit approval before resolving it. |
| Correct behavior may surprise members | Preserve it. Consider a clarification in the rules or a change to the member experience for review. |

**New or revised product decisions require explicit approval.**

Record each approved decision and its rationale in the relevant design
document. Follow the [writing guidelines](spec/design/meta/writing.md).

When a decision changes modeled behavior, update the rules, reference
model and accepted scenarios together and verify that they agree.
A principle or presentation decision alone may need only documentation.
Keep proposals in discussion until approved.

## Architectural boundaries

| Component | Responsibility |
|---|---|
| `tabacus_rules` | Product logic and financial calculations |
| Casebook | Execute stories, check expectations and record outcomes |
| Research tools | Manage findings and verify reproducibility |
| Viewer | Present and explain recorded outcomes |
| Skills | Investigation, judgment, interpretation and workflow orchestration |

Other components may aggregate and compare recorded facts. Keep product
calculations in `tabacus_rules`.

Reuse Casebook's `RunResult` across reporting, research and visualization.
Introduce additional representations only where necessary.

Keep findings self-contained and independently removable. Distinguish
recorded facts, authored Casebook commentary and AI interpretations.

Implement deterministic operations and validation in code. Design Python
tooling so agents can compose operations independently.

## Engineering philosophy

**Optimize for the simplicity of the resulting system.** Consider how much
a new contributor needs to understand to make a change confidently.

- Favor readable, straightforward implementations that address current requirements.
- Introduce abstractions when they capture a meaningful concept or substantially
  simplify code. Some duplication is acceptable.
- Evolve internal APIs freely. Migrate callers and remove obsolete implementations
  together. Preserve established external contracts.
- Simplify closely related code proactively. Surface larger, unrelated cleanup
  opportunities separately.
- Validate at meaningful boundaries, trust internal invariants and fail clearly.
  Avoid speculative fallbacks and redundant validation.

### Python conventions

**Use modern Python features where they simplify the resulting code.**
Target the Python version declared in [spec/pyproject.toml](spec/pyproject.toml).
Avoid compatibility patterns for older Python versions.

- Prefer `match`/`case` for dispatch across domain variants, matching combinations
  of values and destructuring nested data. Use `if`, `isinstance` and conditional
  expressions for simple checks, guards and transformations.
- Use exhaustive matching with `assert_never()` where introducing a new variant
  should require revisiting the implementation.
- Prefer `type` statements, inline generic parameters, built-in collection
  types and `X | Y` unions.
- Keep imports eager and at module scope by default. Use explicit `lazy import`
  or `lazy from` to resolve circular dependencies or defer functionality that
  callers may never use. Annotation-only usage alone does not justify a lazy
  import.
- Follow surrounding idioms where they remain appropriate.

## Verification

Run focused checks during development and the full applicable suite before
finishing. Use `just check` for comprehensive verification. See the
[specification README](spec/README.md#development) for individual checks.

Keep verification proportionate. Documentation changes may warrant checking
links, examples and consistency alone.

- Test meaningful behavior, invariants, boundaries and failure modes.
  Strengthen existing coverage where possible.
- Use accepted scenarios to protect product behavior and Python tests to
  verify implementation and tooling.
- Verify affected research findings. Preserve legitimate evidence, including
  reproducible failed expectations.

Never weaken expectations, suppress failures or change accepted scenarios
solely to make checks pass. Investigate discrepancies and establish the
intended behavior.

Report what passed, what failed and what remains unchecked.

## Documentation conventions

| Information | Location |
|---|---|
| Purpose, architecture and engineering rationale | `README.md` |
| API contracts, parameters and edge cases | Python docstrings |
| Detailed instructions and worked examples | Dedicated guides |
| Agent workflows and responsibilities | `SKILL.md` |
| Agent-specific recipes and implementation guidance | Skill references |
| Product decisions and rationale | [Design documents](spec/design/README.md) |
| Executable examples of agreed behavior | [Accepted Casebook scenarios](spec/scenarios/README.md) |

Name dedicated guides after their subject or task using lowercase, hyphenated
filenames such as `writing-findings.md`.

### Docstrings and comments

**Document what a reader would otherwise have to infer by tracing the code.**
Match the depth of explanation to the complexity of the concept.

- **Module docstrings** establish the mental model needed to understand
  the implementation. Explain important relationships, mechanisms and
  assumptions.
- **Type and function docstrings** describe contracts, guarantees and
  edge cases. Explain when changes take effect and what operations
  preserve. Document public APIs where defined.
- **Inline comments** explain non-obvious implementation choices close
  to the relevant code.

Keep explanations concise. One sentence often suffices. Self-explanatory
private helpers may omit documentation. Avoid restating the implementation
or repeating explanations without a clear benefit to local understanding.

Use diagrams to clarify relationships and processes. Use short,
deterministic examples to illustrate subtle behavior. Reserve multi-step
stories for Casebook.

Use consistent terminology throughout. For product concepts, consult
the relevant Markdown files in `spec/design/`. Their `scope` properties
describe the subjects they cover.

### READMEs

Help newcomers understand a directory's purpose, how it fits into Tabacus and
where to start.

- Explain fundamental concepts, relationships, component responsibilities and
  important design decisions.
- Use diagrams when helpful.
- Where useful, include one self-contained, preferably hypothetical example.
  Briefly comment each relevant API call.
- Link to detailed explanations instead of duplicating them.

Aim for roughly 80 lines. Operator handbooks and teaching guides may warrant more space.

**A new feature does not automatically warrant a README update.** Add material
when it changes the reader's understanding of the architecture, purpose or
starting point.

Review the README as a whole when editing. Consolidate overlapping explanations,
remove obsolete material and preserve its level of abstraction.
