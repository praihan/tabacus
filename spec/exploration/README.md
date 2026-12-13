# Explore and review Tabacus

Open this checkout in Codex and ask [`$tabacus-review`](../../.agents/skills/tabacus-review/SKILL.md)
to walk through the inbox, or start with `$tabacus-review 001`. Ask questions,
try another amount or disagree with the reasoning. The reviewer runs experiments
and maintains the records as you talk. A clear product choice can become a
decision. Exploring a view leaves the question open.

For a read-only walkthrough, ask [`$tabacus-visualize`](../../.agents/skills/tabacus-visualize/SKILL.md)
about a number or an accepted ID such as `splits.correct_settled_rent`.
Both skills use the same read-only [group viewer](../../.agents/skills/tabacus-visualize/references/viewer.md)
when Visualize is available. Select an event to see **What changed?** and
open **Details** for the original receipt. Use **View as** for one member or
the whole group. **Case** compares variations at the chosen review focus.
An optional **AI interpretation** explains a surprising outcome. Open the
**Debug toolbox** for Casebook checks at the selected event. Ask Codex in
chat to try an edit. Generated views stay outside Git. In a session without
inline visualization, the [reviewer](REVIEWER.md) can walk through the same
evidence in text.

| What you say | What the reviewer does |
| --- | --- |
| “What if Bo paid $9 instead?” | Replays a variation and explains what changes. |
| “Maybe that trade-off is fine.” | Keeps it as an open thought. |
| “We've decided to keep this rule.” | Records the decision, reasoning and scope. |

## Start an exploration

Set up the [spec environment](../README.md) with `uv sync --locked` in
`spec/`. With `just` and the Codex CLI installed, run `just explore` for
[one supervised investigation](EXPLORER.md). It updates the
[research map](research.md) and leaves the results for review.
Ask `$tabacus-review` about open findings, routine coverage or decisions
awaiting a spec update.

## Research records

Agents maintain Markdown with TOML between `+++` lines. Each numbered
folder in `findings/` or `coverage/` contains a `finding.md` and executable
`cases.py`. The folder number is unique across both queues. Start new
findings with this header, followed by the title and member story.

```markdown
+++
status = "open"
areas = ["settlement"]
+++

# A sentence describing the member's question
```

- **Discussion** can be `open`, `resolved` or `dismissed`.
- Keep the original evidence and use a dated `notes.md` for reasoning,
  follow-ups and links to relevant Casebook examples.
- Keep [product decisions](decisions/README.md) separate from review notes.
  They may span multiple findings. Incorporate them into the written spec
  in a separate pass when requested.

## Agent checks

Read the Markdown files directly to review the inbox and decisions. Only
run Python when checking records or executing trusted Casebook declarations.
Use the project interpreter from `spec/`.

- After editing research records, call `exploration.candidates.validate_records()`.
  This checks the metadata, unique numbers and decision references without
  running candidate code.
- Use `exploration.replay.run_source("001")` for a specific item, including
  closed items, or pass an accepted scenario ID. Use `run_open()` from the
  same module to check all open findings and coverage.
- Inspect every returned `RunResult.passed`. A failed expectation returns a
  result so the agent can show the discrepancy. Use
  `casebook.reporting.render_failure(result)` for the trace and pass the
  same result to the viewer if needed.
