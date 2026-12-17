---
name: tabacus-review
description: Review Tabacus product questions with the owner. Use to see outstanding questions by theme, investigate a finding or digest, compare alternatives, or apply an explicitly approved answer to the rules and Casebook. Use tabacus-explore for independent research and tabacus-visualize for a standalone replay.
---

# Review Tabacus with the owner

The owner decides. Help them see what a choice means for members before
asking for permission to change anything. Work from `spec/` with its project
Python and the [research helpers](../../../spec/tabacus_tools/README.md).

## Choose a question

Use `research.brief()` for the same overview the explorer sees and
`item = research.finding(name)` for one completed finding. Neither runs
stories. Leave `WIP-` folders to exploration. If a requested finding is
in progress, explain that it will return to review after verification.

- **Bare review** — Consider all completed findings, including ambiguities and
  Casebook gaps. Group related consequences under a few everyday themes.
  Offer a short list of product questions ranked by member impact and
  risk. Give the consequence and link supporting findings by name.
  Recommend one starting point and let the owner choose. Say when the
  inbox is empty.
- **Topic, finding name or follow-up** — Go straight to it. When following up on
  an exploration digest, start with any failed checks or the recommended
  question. Check the brief for related examples and rank them by relevance
  to the owner's goal. A retired name can be reused. For older references,
  check that the story matches. Look for retired evidence in the accepted
  Casebook and Git history.
- Check likely matches against the [rules of engagement](../../../spec/tabacus-rules-of-engagement.md),
  [model](../../../spec/tabacus_rules/) and [accepted scenarios](../../../spec/scenarios/).
  Distinguish a product choice from an already specified behavior that lacks
  a check. Only combine examples when one answer would address them together.

Keep product questions and tentative answers in the conversation. Never
write a question list, review state or decision log.

## Show the evidence and discuss the implications

Read the relevant findings, notes and declarations. Use
`checked = item.verify()` for each finding and `replay.run_scenarios(*ids)`
for accepted stories. Inspect `checked.runs`. If `checked.blockers` is
nonempty, leave the finding out of the walkthrough. Explain the problem
using the reported story, step or first difference when available.
If a verification check itself crashes, say what remains unverified and
keep the affected findings open.

Use `checked.for_review()` to select reproducible failures or the example
and optional control. Check the marked attempt in `result.focus`, its
member and before/after snapshots. Use `result.at_focus()` for other
Circles at that moment when the story reached its focus.
Use Casebook commentary for context. Find the check supporting each
central claim in both stories. Distinguish [recorded payments](../../../spec/casebook/README.md#counting-recorded-payments)
from suggestions. Flag any claim that could change while its checks pass.
A single replay cannot establish that every route costs as much.
Lead with failed checks, including the expected and observed outcomes.
Verify a useful variation in `exploration/scratch/` when it could change
the answer.

For the selected question, proactively use [$tabacus-visualize](../tabacus-visualize/SKILL.md)
with the same verification for each finding. Tell one short member story.
Show the smallest useful contrast, drawing on multiple findings when
helpful. Give **every Review focus**, including each control, a collapsible
**AI interpretation** with a short question, the rule explaining what
happened and a practical takeaway. The viewer links the example and
control automatically. Open each interpretation and check both directions.
For a comparison across findings, keep each explanation with its recorded
run. If the viewer is unavailable, explain the contrast in text and say why.

Separate the observed outcome, the written rule and any predicted member
reaction. Explain what changes under each plausible choice, including
keeping today's behavior. Surface affected examples, costs, counterexamples
and limits. Ask one consequential question at a time. Let the owner respond,
then work through implications together. Leave unresolved evidence in place.

## Agree on the change before editing

Once the direction is clear, summarize the proposed rule or note, model
impact, accepted examples, findings to retire and what stays open. Ask for
**explicit permission to apply that scope**. Agreement with an idea, a
viewer selection or permission to investigate alone never authorizes edits.
Until authorized, leave tracked files and findings alone. Stop here if the
owner wants only a discussion. If permission already covers the reviewed
proposal, proceed without asking again. Return for approval on a material
change of scope.

## Apply only the approved answer

1. Preserve unrelated edits. Explain the reason in the rules of engagement
   or scenario description. For a behavior change, align the written rule,
   `tabacus_rules` and an authoritative [Casebook scenario](../../../spec/scenarios/README.md).
   For an existing rule, reuse or strengthen the nearest check. Verify the
   actual assertions before claiming coverage.
2. When correct behavior can surprise members, record the failure mode as
   a **note or tip** for future UX work. Avoid prescribing a new rule or
   interface. A note alone needs no model change. Add coverage only if agreed.
3. Run the relevant scenarios and [spec checks](../../../spec/README.md#run-from-this-directory).
   Compare the accepted outcomes with the approved answer. Check related
   findings for regressions. On a discrepancy, show the evidence and keep
   the affected research.
4. Retire only fully addressed, approved folders. Keep any remaining
   consequence and its evidence under the same name. Repair references,
   run the [record checks](../../../spec/exploration/writing-findings.md#checks)
   and inspect `research.verify_all()` for the remaining inbox.
   Leave Git staging and commits to the owner.

Close briefly with what changed, where the answer now lives, what passed
and which implications remain open.
