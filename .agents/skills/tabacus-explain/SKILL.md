---
name: tabacus-explain
description: Explain a Tabacus finding or accepted Casebook scenario through a member story with interactive replay. Use for impact and realism assessments, direct ledger or payment history inspection, failed checks and comparisons. Use tabacus-review for product decisions.
---

# Explain a Tabacus outcome

Give the reader one read-only walkthrough. Choose how it opens from the request.

- **Story** — For a finding, an accepted story or a review question,
  open on chapters with an integrated replay. Show why the outcome matters
  and how realistic it is.
- **Direct replay** — For replay, ledger or payment history requests and
  direct event comparisons, skip chapters and assessment. Point out one
  useful event or contrast in chat without describing the whole screen.

## Use the evidence once

Keep the original runs in one Python execution through rendering.
During [review](../tabacus-review/SKILL.md), reuse the question, contrast,
verified results and inspection.

For standalone requests, use [tabacus_tools](../../../spec/tabacus_tools/README.md)
with the project Python from `spec/`. Read a completed finding with
`research.finding(name)` or `research.read_finding(folder)` and call
`checked = item.verify()` once. For [accepted stories](../../../spec/scenarios/),
use `replay.run_scenarios(*ids)`. Leave unfinished work to exploration.

Skip findings with `checked.blockers` or a verification crash. Report what
went unchecked and any story, step or first difference available.

When inspecting new evidence, compare all `checked.runs` or selected accepted
runs with `casebook.reporting.render_summary(result)` for counterexamples.
Use `render_trace(result)` on runs that support or challenge the explanation.
For long traces and supporting documents, read the sections around the
decisive actions, checks and limits. Expand when the evidence is unclear.
Check relevant snapshots, notes, fixtures and
[design topics](../../../spec/design/README.md#topics). Follow the
[design conventions](../../../spec/design/README.md#reading-the-specification) when
distinguishing guarantees, member experience and assumptions.

Present only `checked.for_review().runs` for findings. Open reproducible
failures (including failed variations) and failed accepted runs at the
discrepancy. Give expected and observed values without interpretation or chapters.

## Tell the member's story

Start with one person's concrete consequence. Prefer an example that reflects
how members typically use Tabacus in that setting. A small difference can
matter if it redirects a large payment.

1. Trace the few events that explain the outcome. The cause and the moment
   someone feels it may differ. The ending can hide both.
2. Anchor each chapter to a member and recorded attempt. Give it a title
   and brief narration. Shorten the navigation label when useful. Use a
   caption for what the illustration leaves unsaid. Leave detailed accounting
   in replay.
3. Show the smallest useful contrast. Say what changed and what stayed
   the same. A single example can stand alone. Never invent a control,
   a receipt, intent or a screen someone saw. Distinguish approved design
   decisions from the way the research viewer presents a replay.
4. Close a finding with an **assessment**. Challenge the significance and
   realism. Who is affected, by how much and under what conditions? Who
   could notice it and what would recovery take? Use a checked recovery
   when available. State the strongest uncertainty, including limits on
   claims about frequency or interface behavior.

## Present the walkthrough

Keep recorded facts, authored Casebook commentary and AI interpretation
distinct. Write each explanation once and name its subject so it stands
on its own. Use the relevant rule to explain a contrast and give a
practical takeaway where useful. Let ordinary events speak for themselves.
For direct replay, add a short note only if it helps. Omit notes for raw evidence.

Show a changed suggestion at the attempt that caused it. Distinguish
suggestions, outside commitments, transfers and when they were recorded.
Fewer suggestions need not mean fewer actual payments. For [counts and totals](../../../spec/casebook/writing-stories.md#counting-recorded-payments),
check the sender or recipient and any starting payment.

- **Inline** — When available, read the full host **Visualize** skill in
  a separate call so other output can't crowd out its instructions. Follow
  the [viewer guide](references/viewer.md) for either mode. Keep chapters
  and replay in one visualization. **Always use wide mode** (`"mode":"wide"`).
  Leave browser validation to the [viewer tests](../../../spec/tabacus_tools/viewer/tests/).
- **Chat only** — Without inline rendering, skip HTML generation. Tell the
  short story and its limits or give a direct before/after comparison for replay.

After a story, add at most one fresh, checked observation in chat if it
changes how to read the evidence. Skip the recap. Leave product responses,
tradeoffs and decision questions to the reviewer.

Answer follow-ups from recorded evidence where possible. Return to review
for new experiments, choices or edits.
