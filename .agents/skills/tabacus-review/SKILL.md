---
name: tabacus-review
description: Review Tabacus product questions with the owner. Use to prioritize findings, weigh product responses or apply an explicitly approved answer. Use tabacus-explain for a standalone story or replay and tabacus-explore for independent research.
---

# Review Tabacus with the owner

Help the owner decide what the evidence means for the product. Keep open
questions and tentative answers in chat. Never write a question list,
review state or decision log.

## Choose a question

Start with the relevant [design documents](../../../spec/design/README.md).
For a design question that needs no replay, discuss the choices directly.

Use the [research tools](../../../spec/tabacus_tools/README.md) from `spec/`
with the project Python. Use `research.brief()` for an overview or go straight
to the named finding or accepted scenarios. Leave `WIP-` folders to exploration.

- **Bare review** — Consider all completed findings, including ambiguities
  and coverage gaps. Group consequences into everyday themes. Offer a short
  list of questions ranked by member impact and risk. Give the consequence
  and link the supporting findings by name. Recommend a starting point and
  let the owner choose. Say when the inbox is empty.
- **Inbox cleanup** — Use the [inbox criteria](../../../spec/exploration/README.md#what-belongs-in-the-inbox)
  to recommend dismissal of stale, redundant or low-value findings.
  Explain what each removal would lose, including any distinct coverage gap.
- **Topic, finding or follow-up** — Go straight to it. From an exploration
  digest, start with failed checks or the recommended question. Rank related
  examples by relevance. Names can be reused, so match older references by
  story and look for retired evidence in accepted scenarios and Git history.

Compare the relevant [design topics](../../../spec/design/README.md#topics),
[accepted scenarios](../../../spec/scenarios/) and [reference model](../../../spec/tabacus_rules/).
Consider [expected usage and design priorities](../../../spec/design/README.md#reading-the-specification)
when assessing impact.
Use the [product decision guidance](../../../AGENTS.md#product-decisions)
to distinguish unclear intent, an implementation defect and surprising
but correct behavior. Identify missing coverage separately. Group examples
only when one answer would address them together.

## Examine the evidence

Read the selected finding and call `checked = research.finding(name).verify()`
once, or use `replay.run_scenarios(*ids)` for accepted scenarios. Keep the
original results through rendering in one Python execution. Read and verify
again if the evidence changes.

Report verification crashes and blockers with the story, step or first
difference if known. Omit affected findings from the walkthrough and keep
them open. Lead with reproducible failures, including what was expected
and observed.

Compare all reviewable `checked.runs` or selected accepted runs with
`casebook.reporting.render_summary(result)`. Use `render_trace(result)` to
find the checks behind central claims. Follow those claims into the relevant
notes, declarations and snapshots. Use `result.at_focus()` for other Circles.
Flag claims that could change while checks pass. Distinguish
[recorded payments](../../../spec/casebook/writing-stories.md#counting-recorded-payments)
from suggestions. One route cannot establish the cost of every route. Verify
another variation in `exploration/scratch/` when it could change the answer.

## Explain once, then discuss

For a selected question with verified evidence, lead with one walkthrough.
Give [$tabacus-explain](../tabacus-explain/SKILL.md) the question, smallest
useful contrast, original verification or accepted runs and what you found.

Resume the discussion in the same response. Start from the key uncertainty
or consequence without retelling the story. Answer follow-ups directly.
Reopen the walkthrough only for a useful new view or changed evidence.

Separate observations, approved design decisions and predicted reactions.
Compare plausible choices, including keeping today's behavior. Explain affected
examples, costs, counterexamples and limits. Recommend an answer when
intent is unclear. Ask one consequential question at a time and let the
owner respond.

## Agree on scope before editing

Respect discussion-only requests. Summarize the proposed decision, its
rationale and where it belongs. Identify affected rules, model behavior
and accepted examples. Name the findings to
[resolve, dismiss or defer](../../../spec/exploration/README.md#decide-what-to-change).
Get **explicit permission to apply that scope**. Agreement with an idea,
a viewer selection or permission to investigate alone never authorizes
edits. Leave tracked files and findings alone until authorized. Reuse
existing approval unless the scope changes materially.

## Apply the approved answer

1. Preserve unrelated edits. Record approved product decisions and rationale
   following the [writing guidelines](../../../spec/design/meta/writing.md).
2. For a change to modeled behavior, align the rule, model and
   [accepted story](../../../spec/casebook/writing-stories.md). For existing
   behavior, inspect the nearest assertions before claiming coverage.
   A clarification, principle or presentation decision can stand alone.
   Add or strengthen coverage only when agreed.
3. Verify the approved scope. Check documents for consistency and links.
   Run applicable scenarios and [spec checks](../../../spec/README.md#development).
   Check related findings for regressions. On a discrepancy, show the
   evidence and keep the research.
4. Remove a finding only with explicit approval, after verifying its
   resolution or confirming the owner chose dismissal. Keep any open
   consequences under the same name. Repair references and run
   `research.verify_all()` if the findings check hasn't run since removal.
   Leave staging and commits to the owner.

Close with what changed, where the answer lives, what passed and what
remains open or unchecked.
