---
name: tabacus-story
description: Tell a read-only Tabacus member story from a verified finding or accepted Casebook scenario. Use for a chapter walkthrough, a meaningful comparison or an assessment of how realistic and consequential a finding is. Use tabacus-review for product decisions and tabacus-visualize for direct replay.
---

# Tell a Tabacus member story

Help the owner understand what happened, why it matters and how much
confidence to put in it. Keep the story and its replay together. Leave
product responses, tradeoffs and decision questions to the reviewer.

## Start with the reviewer's evidence

During [review](../tabacus-review/SKILL.md), take the question, useful
contrast and existing verifications or accepted runs. Keep them in one
Python execution through rendering. These are roles in one conversation.
The owner should never have to carry evidence between skills.

For a standalone story, read the [finding](../../../spec/exploration/findings/),
relevant [scenarios](../../../spec/scenarios/) and [rules](../../../spec/tabacus-rules-of-engagement.md).
From `spec/`, use `research.finding(name).verify()` once for a completed
finding or `replay.run_scenarios(*ids)` for accepted stories. Leave work in
progress to exploration.

Use [$tabacus-visualize](../tabacus-visualize/SKILL.md) for the evidence
checks, focus interpretations, replay and inline output. Apply its failure
handling first. Skip a blocked or unverified finding. Show reproducible
failures directly with expected and observed results. Reserve chapters
for passing evidence.

## Find the moment that matters

Read all `checked.runs` for limits and counterexamples. Use only the
original runs in `checked.for_review().runs` in the finding's viewer.
Look at what happened before the focus and what changed afterward.
The action that caused the problem and the moment someone feels it may
be different. The ending can hide both.

- Lead with a concrete consequence for one member. Give just enough context
  to understand what they paid, expected or could see. Let the reader
  follow the few events that explain the outcome.
- Give each chapter a short navigation label, a title and a few sentences.
  Use a caption for an implication the illustration leaves unsaid. Ground
  each scene in the relevant member and recorded attempt. Keep technical
  checks and detailed accounting in replay.
- Show the smallest useful contrast. Say what stayed the same and what
  changed. A single example can stand alone. Never invent a control,
  a receipt, a member's intent or a screen they saw.
- When suggestions change, show the switch at the attempt that caused it.
  Follow the recorded transfers to see who actually paid whom. Keep outside
  commitments such as bank instructions separate from both. A shorter list
  of suggestions need not mean fewer transfers in practice.
- Close a finding with a brief **assessment**. Challenge its significance.
  Who is affected and by how much? What must happen in real use? Who could
  detect it and what would recovery take? Use a checked recovery if one
  exists. Make the strongest remaining uncertainty explicit, including
  when the evidence says little about frequency or interface behavior.

Follow the [chapter recipe](../tabacus-visualize/references/viewer.md#open-a-story-on-chapters)
to build one temporary `viewer.Narrative`. Verify **Inspect replay** at
the cause and consequence, compare marked events when available and
**Return to story**. Keep drafts outside Git. If inline viewing is
unavailable, tell the same short story and its limit in chat.

## Hand back to the reviewer

After the story, add at most one fresh observation in chat when it changes
how to read the finding. A tested variation outside the displayed pair can
be especially useful. Skip the recap. Keep the assessment and observation
free of recommendations, tradeoffs and prompts to choose a response.

For a standalone walkthrough, stop there. During review, continue directly
with the reviewer's discussion in the same response. On follow-up, answer
from the recorded evidence where possible. Return to the reviewer for
new experiments, product choices and any request to change the rules.
