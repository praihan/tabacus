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

When examining evidence, use the project Python from `spec/` and the
[research tools](../../../spec/tabacus_tools/README.md).
For research, use `research.brief()` for the overview or
`item = research.finding(name)` for a completed finding. Leave `WIP-` folders
to exploration until verified. For a request limited to accepted scenarios,
go straight to those stories.

- **Bare review** — Consider all completed findings, including ambiguities
  and coverage gaps. Group consequences into everyday themes. Offer a short
  list of questions ranked by member impact and risk. Give the consequence
  and link the supporting findings by name. Recommend a starting point and
  let the owner choose. Say when the inbox is empty.
- **Topic, finding or follow-up** — Go straight to it. From an exploration
  digest, start with failed checks or the recommended question. Rank related
  examples by relevance. Names can be reused, so match older references by
  story and look for retired evidence in accepted scenarios and Git history.

For modeled behavior, compare the [rules of engagement](../../../spec/design/rules-of-engagement.md),
[accepted scenarios](../../../spec/scenarios/) and [model](../../../spec/tabacus_rules/).
Use the [product decision guidance](../../../AGENTS.md#product-decisions)
to distinguish unclear intent, an implementation defect and surprising
but correct behavior. Identify missing coverage separately. Group examples
only when one answer would address them together.

## Examine the evidence

Read relevant findings, notes and declarations. Call `checked = item.verify()`
once per finding or `replay.run_scenarios(*ids)` for accepted scenarios.
Keep the results through rendering in one Python execution. Read and verify
again if the evidence changes.

Report verification crashes and blockers with the story, step or first
difference if known. Omit affected findings from the walkthrough and keep
them open. Lead with reproducible failures, including what was expected
and observed.

Inspect all reviewable `checked.runs` for variations and limits. Check each
marked attempt, member and snapshots. Use `result.at_focus()` for other Circles
at that moment. Find the assertion behind each central claim. Distinguish
[recorded payments](../../../spec/casebook/writing-stories.md#counting-recorded-payments)
from suggestions. Flag claims that could change while checks pass. One
route cannot establish the cost of every route. Verify another variation
in `exploration/scratch/` when it could change the answer.

## Explain once, then discuss

For a selected question with verified evidence, use
[$tabacus-explain](../tabacus-explain/SKILL.md)
with the question, smallest useful contrast and existing verifications or
accepted runs. Lead with one walkthrough. Let Explain choose the member,
show the consequence and challenge its significance and realism. Use direct
replay for failures or an explicit request to inspect the ledger. Save
product recommendations and tradeoffs for the discussion that follows.

Resume as reviewer in the same response after the walkthrough and any
fresh observation. Start from the key uncertainty or consequence without
retelling the story. On follow-up, answer the owner's point directly.
Reopen the walkthrough only for a useful new view or changed evidence.

Separate observations, approved design decisions and predicted reactions.
Compare plausible choices, including keeping today's behavior. Explain affected
examples, costs, counterexamples and limits. Recommend an answer when
intent is unclear. Ask one consequential question at a time and let the
owner respond. Leave unresolved evidence in place.

## Agree on scope before editing

Respect discussion-only requests. Summarize the proposed decision, its
rationale and where it belongs. Identify any affected rules, model behavior,
accepted examples, findings to retire and what stays open.
Get **explicit permission to apply that scope**. Agreement with an idea,
a viewer selection or permission to investigate alone never authorizes
edits. Leave tracked files and findings alone until authorized. Reuse
existing approval unless the scope changes materially.

## Apply the approved answer

1. Preserve unrelated edits. Record the decision and rationale in the
   relevant [design document](../../../spec/design/README.md). Use
   [principles](../../../spec/design/principles.md) for tradeoffs across
   the product, the rules for member guarantees and product behavior, and
   [member experience](../../../spec/design/member-experience.md) for
   presentation, interaction, terminology and navigation.
2. For a change to modeled behavior, align the rule, model and
   [accepted story](../../../spec/casebook/writing-stories.md). For existing
   behavior, inspect the nearest assertions before claiming coverage.
   A clarification, principle or presentation decision can stand alone.
   Add or strengthen coverage only when agreed.
3. Verify the approved scope. Check documents for consistency and links.
   Run applicable scenarios and [spec checks](../../../spec/README.md#development).
   Check related findings for regressions. On a discrepancy, show the
   evidence and keep the research.
4. Retire only fully addressed, approved folders. Keep remaining consequences
   and evidence under the same name. After retirement, repair references
   and inspect `research.verify_all()` for the remaining inbox. Leave
   staging and commits to the owner.

Close with what changed, where the answer lives, what passed and what
remains open or unchecked.
