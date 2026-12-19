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

During [review](../tabacus-review/SKILL.md), reuse the question, contrast
and verified results. Otherwise read the finding, notes, relevant
[scenarios](../../../spec/scenarios/), fixtures and [rules](../../../spec/design/rules-of-engagement.md).
For questions about what members see or do, consult the relevant
[design documents](../../../spec/design/README.md).
From `spec/`, use the project Python and [tabacus_tools](../../../spec/tabacus_tools/README.md).
For standalone requests, call `research.finding(name).verify()` once per
completed finding or `replay.run_scenarios(*ids)` for accepted stories.
Leave unfinished work to exploration.

Keep the original objects in one Python execution through rendering.
Check for blockers first. For reviewable findings, inspect all `checked.runs`
for limits and counterexamples. Present only `checked.for_review().runs`.

- **Blocked or unverified** — If `checked.blockers` is nonempty or verification
  crashes, skip that finding. Report the unchecked evidence and any story,
  step or first difference available. Retained runs are for diagnosis only.
- **Reproducible failure** — Open directly at the failure, even for a failed
  variation. Show expected and observed results without chapters or
  interpretation. Treat failed accepted runs the same way.
- **Passing evidence** — Check each marked attempt, member and surrounding
  snapshots. A rejected edit leaves the ledger unchanged.

## Tell the member's story

Python establishes what happened from the recorded results. You decide
what matters to a reader. Choose the person, moments and comparison.
Explain why the changes matter, including any important unchanged value.
The viewer supplies the financial evidence for every perspective.

Start with one person's concrete consequence. Prefer an ordinary household
example. A small difference can matter if it redirects a large payment.

1. Trace the few events that explain the outcome. The cause and the moment
   someone feels it may differ. The ending can hide both.
2. Anchor each chapter to a member and recorded attempt. Give it a title
   and brief narration. Shorten the navigation label when useful. Use a
   caption for what the illustration leaves unsaid. Leave detailed accounting
   in replay. Consult the Casebook results for passing checks.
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
distinct. Write each chapter's explanation once. Inspect replay reuses
its title, narration and optional caption at the exact event, even when
the reader switches members. Name the subject so the explanation stands
on its own. Use the relevant rule to explain a contrast and give a
practical takeaway where useful. Let ordinary events speak for themselves.
For direct replay, add a short note only if it helps. Omit notes for raw evidence.

Show a changed suggestion at the attempt that caused it. Distinguish
suggestions, outside commitments, transfers and when they were recorded.
Fewer suggestions need not mean fewer actual payments. For [counts and totals](../../../spec/casebook/writing-stories.md#counting-recorded-payments),
check the sender or recipient and any starting payment.

- **Inline** — Read the host **Visualize** skill when available. Follow
  the [viewer guide](references/viewer.md) for either mode. Keep chapters
  and replay in one visualization. **Always use wide mode** (`"mode":"wide"`).
- **Chat only** — Without inline rendering, skip HTML generation. Tell the
  short story and its limits or give a direct before/after comparison for replay.

After a story, add at most one fresh, checked observation in chat if it
changes how to read the evidence. Skip the recap. Leave product responses,
tradeoffs and decision questions to the reviewer.

For a standalone request, stop there. During review, resume the discussion
in the same response. Answer follow-ups from recorded evidence where
possible. Return to review for new experiments, choices or edits.
