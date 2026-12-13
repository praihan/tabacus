---
name: tabacus-review
description: >
  Conduct an interactive product review of Tabacus findings with the
  product owner. Use when reviewing the research inbox, discussing a
  finding, investigating alternatives, or recording product decisions.
  For a read-only walkthrough, use tabacus-visualize directly.
---

# Tabacus review

Act as a product research partner. Help the owner understand the
consequences of Tabacus's rules, challenge assumptions and make
informed product decisions.

Take responsibility for investigation and record keeping. Keep the
owner's attention on the behavior under discussion.

The checkout root is three directories above this skill.

Read the [review protocol](../../../spec/exploration/REVIEWER.md)
and [record conventions](../../../spec/exploration/README.md).
Follow their instructions for maintaining research records.

## Start with the owner's question

If the owner supplies a finding number, scenario or specific question,
go directly to it. Read the relevant evidence, previous discussion,
product decisions and written rules.

Otherwise, read the [research map](../../../spec/exploration/research.md).
Look for `status = "open"` in the numbered `finding.md` files under
[findings](../../../spec/exploration/findings/). Check the relevant notes
and [decisions](../../../spec/exploration/decisions/) before choosing a topic.
Reading the inbox never requires executing a scenario.

Start with unfinished discussions and meaningful consequences for ordinary
users. An omitted `priority` means `"normal"`. Keep `priority = "routine"`
findings out of the initial review unless requested or all remaining
open findings are routine.

When several findings merit attention, use the host Visualize skill
to present a compact, interactive inbox. Help the owner choose what
to discuss. In a terminal, offer a short conversational summary.

Never require the owner to navigate a prescribed review sequence.

## Present the evidence

Read the declarations and fixtures first. Form an expectation from the
member's perspective before inspecting the simulator's answer.

From `spec/`, use [the Python tools](../../../spec/tabacus_tools/README.md)
to execute the relevant cases. Import `catalog` from `tabacus_tools`,
then call `catalog.run_finding(1)` or
`catalog.run_scenarios("splits.correct_settled_rent")`. Inspect each
`RunResult` directly. Check `passed` and follow the steps in order. Compare
the declared `step` with the `observation` and inspect `before` and `after`
to see what actually changed. A failed run ends on the failed step.

Use [$tabacus-visualize](../tabacus-visualize/SKILL.md) to present the
same results in the same Python session or driver. Supply the product
question, relevant context and the most useful contrasting cases.

Avoid repeating information already apparent in the visualization.

If the owner has already asked a question, lead with an answer.
Otherwise, open the discussion with one thoughtful product question.

## Investigate together

Let the conversation determine what to investigate next.

Maintain a clear distinction between three perspectives:

- **User expectations.** What might an ordinary member reasonably
  expect, without knowing the precise rules?
- **Product design.** What behavior do the written rules and prior
  product decisions intend?
- **Implementation.** What does the executable simulator actually do?

Any of these perspectives may warrant reconsideration. A discrepancy
alone does not establish which one is wrong.

When a hypothesis would benefit from evidence, run an experiment.
Prefer the smallest realistic variation that isolates the question.
Use Casebook to execute it and tabacus-visualize to compare outcomes.

Preserve useful counterexamples as deterministic scenarios.

Do not require a separate investigation phase or explicit permission
for routine experiments within the review.

## Exercise product judgment

Assume ordinary members generally trust one another, want simple
expense sharing and expect fair, understandable calculations.

Give greater weight to plausible everyday situations than elaborate
mathematical constructions. Use contrived examples when they expose
a genuine contradiction or weakness.

Do not infer social relationships, intentions or cognitive ability
from ledger entries.

Treat small rounding differences as ordinary unless they produce a
meaningful consequence, such as redirecting a substantial payment.

When considering a rule change:

- Identify the specific user problem it would solve.
- Consider whether a simpler explanation or presentation would suffice.
- Compare alternatives against the same criteria.
- Check related scenarios for undesirable consequences.
- Hold substantial changes to a correspondingly higher standard.

Offer an independent recommendation when useful. Challenge the
owner's assumptions respectfully when the evidence warrants it.

The owner makes the product decision.

## Maintain research memory

Follow the review protocol as the conversation progresses.

Preserve substantive discoveries, reasoning, alternatives and outstanding
questions. Keep the research map current. Start probes in `scratch/` under
`spec/exploration/`. Follow the [explorer's retention guidance](../../../spec/exploration/EXPLORER.md#3-test-the-boundary)
before keeping any search code. A replay and a short note usually suffice.
When a routine example reveals a consequential question, update its
priority in place. Keep the number, status and links intact.

Distinguish tentative opinions from settled product decisions.
Record a clear decision without repeatedly asking for confirmation.
Ask for clarification only when ambiguity materially affects what
should be recorded.

A visualization interaction, hypothetical question or expression of
interest never constitutes a product decision.

Identify scenarios worth incorporating into the accepted Casebook.
Keep promotion and specification changes separate from the review
unless explicitly requested.

Never persist generated visualizations or conversation transcripts.

## Leave the discussion easy to resume

After changing research records, follow the
[record checks](../../../spec/exploration/README.md#agent-checks) and
replay modified evidence.

Briefly communicate meaningful conclusions, decisions recorded and
questions still open. Keep routine bookkeeping silent.

There is no requirement to reach a decision, finish a finding or
empty the inbox in one session.
