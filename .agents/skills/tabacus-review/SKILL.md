---
name: tabacus-review
description: Review Tabacus product questions with the owner. Use to prioritize open questions, review a finding through a member story, compare product responses or apply an explicitly approved answer to the rules and Casebook. Use tabacus-explore for independent research and tabacus-story for a standalone walkthrough.
---

# Review Tabacus with the owner

The owner decides. Help them see what a choice means for members before
asking for permission to change anything. Work from `spec/` with its project
Python and the [research helpers](../../../spec/tabacus_tools/README.md).

## Choose a question

Use `research.brief()` for the same overview the explorer sees and
`item = research.finding(name)` for one completed finding. Neither runs
stories.

Leave `WIP-` folders to exploration. If a requested finding is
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

Check likely matches against the [rules of engagement](../../../spec/tabacus-rules-of-engagement.md),
[model](../../../spec/tabacus_rules/) and [accepted scenarios](../../../spec/scenarios/).

Distinguish a product choice from an already specified behavior that lacks
a check. Only combine examples when one answer would address them together.

Keep product questions and tentative answers in the conversation. Never
write a question list, review state or decision log.

## Verify the evidence

Read the relevant findings, notes and declarations. Use
`checked = item.verify()` once per finding and `replay.run_scenarios(*ids)`
for accepted stories. Keep these objects through rendering in one Python
execution. If the evidence changes, read and verify it again.

If `checked.blockers` is nonempty, leave the finding out of the walkthrough.
Use retained runs only for diagnosis in that case. Explain the problem
using the reported story, step or first difference when available.

If a verification check itself crashes, say what remains unverified and
keep the affected findings open.

Inspect all `checked.runs` for useful variations and limits. Use
`selection = checked.for_review()` to select reproducible failures or the
example and optional control. Read `selection.runs` in review order.

Lead with failed checks, including the expected and observed outcomes.
For reproducible failures, use [$tabacus-visualize](../tabacus-visualize/SKILL.md)
to open the failure directly without chapters or interpretations.

For a passing finding, check the marked attempt in `result.focus`, its
member and before/after snapshots. Use `result.at_focus()` for other
Circles at that moment when the story reached its focus.

Use Casebook commentary for context. Find the check supporting each
central claim in each story. Distinguish [recorded payments](../../../spec/casebook/writing-stories.md#counting-recorded-payments)
from suggestions.

Flag any claim that could change while its checks pass.
A single replay cannot establish that every route costs as much.

Verify a further variation in `exploration/scratch/` when it could change
the answer.

## Tell the story and pick up the discussion

For a selected question with passing evidence, use
[$tabacus-story](../tabacus-story/SKILL.md).

Give the storyteller the question, the smallest useful contrast and the
existing verification for each finding or the recorded scenario runs.
The storyteller chooses the member and chapters, checks the integrated
replay and challenges the significance and realism of the outcome.

For an explicit request to inspect the ledger directly, use
[$tabacus-visualize](../tabacus-visualize/SKILL.md).

Present one walkthrough. After the storyteller's assessment and any fresh
observation, resume as reviewer in the same response. Pick up the key
uncertainty or consequence without retelling the story.

Keep the product discussion in chat. On follow-up, address the owner's point directly.
Reopen the story only when a different view or new evidence would help.

Separate the observed outcome, the written rule and any predicted member
reaction. Explain what changes under each plausible choice, including
keeping today's behavior. Surface affected examples, costs, counterexamples
and limits.

Ask one consequential question at a time. Let the owner respond,
then work through implications together. Leave unresolved evidence in place.

## Agree on the change before editing

Once the direction is clear, summarize the proposed rule or note, model
impact, accepted examples, findings to retire and what stays open.

Ask for **explicit permission to apply that scope**.

Agreement with an idea, a viewer selection or permission to investigate
alone never authorizes edits.

Until authorized, leave tracked files and findings alone. Stop here if the
owner wants only a discussion. If permission already covers the reviewed
proposal, proceed without asking again. Return for approval on a material
change of scope.

## Apply only the approved answer

1. Preserve unrelated edits. Explain the reason in the rules of engagement
   or scenario description. For a behavior change, align the written rule,
   `tabacus_rules` and an authoritative [Casebook scenario](../../../spec/scenarios/README.md).
   Follow the [story authoring guide](../../../spec/casebook/writing-stories.md).
   For an existing rule, reuse or strengthen the nearest check. Verify the
   actual assertions before claiming coverage.
2. When correct behavior can surprise members, record the failure mode as
   a **note or tip** for future UX work. Avoid prescribing a new rule or
   interface. A note alone needs no model change. Add coverage only if agreed.
3. Run the relevant scenarios and [spec checks](../../../spec/README.md#development).
   Compare the accepted outcomes with the approved answer. Check related
   findings for regressions. On a discrepancy, show the evidence and keep
   the affected research.
4. Retire only fully addressed, approved folders. Keep any remaining
   consequence and its evidence under the same name. Repair references and
   inspect the issues returned by `research.verify_all()` for the remaining inbox.
   Leave Git staging and commits to the owner.

Close briefly with what changed, where the answer now lives, what passed
and which implications remain open.
