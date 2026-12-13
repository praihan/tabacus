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
chat to try an edit. Generated views stay outside Git. From a terminal,
`just review [number]` starts the same discussion with a text fallback.

| What you say | What the reviewer does |
| --- | --- |
| “What if Bo paid $9 instead?” | Replays a variation and explains what changes. |
| “Maybe that trade-off is fine.” | Keeps it as an open thought. |
| “We've decided to keep this rule.” | Records the decision, reasoning and scope. |

### Commands

| Command | Purpose |
| --- | --- |
| `just explore` | Run [one supervised investigation](EXPLORER.md) and update the [research map](research.md). |
| `just review [number]` | [Discuss findings](REVIEWER.md), including routine coverage, and save decisions. |
| `just` or `just inbox` | See open questions and the count of routine coverage items. |
| `just replay [number]` | Replay open evidence, or request the timeline for any item by number. |
| `just decisions` | List product decisions, related findings and outstanding spec updates. |
| `just validate` | Check record formats and links to findings and spec documents. |

Use `just` 1.45 or newer and the Codex CLI. Set up the [spec environment](../README.md)
with `uv sync --locked` in `spec/`. In a terminal, review starts
interactive Codex in `spec/exploration/`. Without a terminal it prints an
assignment for the current agent. No command stages or commits changes.
Replay runs local candidate Python.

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
